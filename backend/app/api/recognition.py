from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
import json
import time
import uuid
import os
from sqlalchemy.orm import Session

from ..services.ocr_service import OCRService
from ..models.database import RecognitionTask, User, get_db
from ..core.auth import get_current_user, get_current_user_by_api_key
from ..core.config import settings
from ..tasks.recognition_tasks import process_pen_input_task, process_image_task

router = APIRouter()
ocr_service = OCRService()

# 请求模型
class PenInputRequest(BaseModel):
    stroke_data: List[Dict[str, Any]]
    canvas_width: int = 800
    canvas_height: int = 600
    language: str = "zh-CN"

class BatchRequest(BaseModel):
    tasks: List[Dict[str, Any]]

# 响应模型
class RecognitionResponse(BaseModel):
    task_id: str
    status: str
    results: Optional[List[Dict[str, Any]]] = None
    processing_time: Optional[float] = None
    error_message: Optional[str] = None

@router.post("/pen-input", response_model=RecognitionResponse)
async def recognize_pen_input(
    request: PenInputRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user_by_api_key),
    db: Session = Depends(get_db)
):
    """手写笔输入识别"""
    try:
        # 生成任务ID
        task_uuid = str(uuid.uuid4())
        
        # 创建任务记录
        task = RecognitionTask(
            user_id=current_user.id,
            task_uuid=task_uuid,
            input_type="pen_input",
            input_data=json.dumps(request.stroke_data),
            status="pending"
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        
        # 启动后台任务
        background_tasks.add_task(
            process_pen_input_task,
            task.id,
            request.stroke_data
        )
        
        return RecognitionResponse(
            task_id=task_uuid,
            status="pending"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/image", response_model=RecognitionResponse)
async def recognize_image(
    image: UploadFile = File(...),
    language: str = Form("zh-CN"),
    detect_tables: bool = Form(True),
    detect_math: bool = Form(False),
    background_tasks: BackgroundTasks = None,
    current_user: User = Depends(get_current_user_by_api_key),
    db: Session = Depends(get_db)
):
    """图片识别"""
    try:
        # 验证文件类型
        if not any(image.filename.lower().endswith(ext) for ext in settings.ALLOWED_EXTENSIONS):
            raise HTTPException(status_code=400, detail="不支持的文件类型")
        
        # 验证文件大小
        if image.size > settings.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="文件大小超过限制")
        
        # 生成任务ID
        task_uuid = str(uuid.uuid4())
        
        # 保存上传的文件
        file_path = os.path.join(settings.UPLOAD_DIR, f"{task_uuid}_{image.filename}")
        with open(file_path, "wb") as buffer:
            content = await image.read()
            buffer.write(content)
        
        # 创建任务记录
        task = RecognitionTask(
            user_id=current_user.id,
            task_uuid=task_uuid,
            input_type="photo",
            input_data=file_path,
            status="pending"
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        
        # 启动后台任务
        if background_tasks:
            background_tasks.add_task(
                process_image_task,
                task.id,
                file_path,
                {
                    "language": language,
                    "detect_tables": detect_tables,
                    "detect_math": detect_math
                }
            )
        
        return RecognitionResponse(
            task_id=task_uuid,
            status="pending"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/tasks/{task_id}/result", response_model=RecognitionResponse)
async def get_task_result(
    task_id: str,
    current_user: User = Depends(get_current_user_by_api_key),
    db: Session = Depends(get_db)
):
    """获取识别结果"""
    try:
        # 查找任务
        task = db.query(RecognitionTask).filter(
            RecognitionTask.task_uuid == task_id,
            RecognitionTask.user_id == current_user.id
        ).first()
        
        if not task:
            raise HTTPException(status_code=404, detail="任务不存在")
        
        # 解析结果
        results = None
        if task.recognition_result:
            results = json.loads(task.recognition_result)
        
        return RecognitionResponse(
            task_id=task_id,
            status=task.status,
            results=results,
            processing_time=task.processing_time,
            error_message=task.error_message
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/batch", response_model=List[RecognitionResponse])
async def batch_recognize(
    request: BatchRequest,
    current_user: User = Depends(get_current_user_by_api_key),
    db: Session = Depends(get_db)
):
    """批量识别"""
    try:
        responses = []
        
        for task_data in request.tasks:
            task_type = task_data.get("type")
            task_uuid = str(uuid.uuid4())
            
            if task_type == "pen_input":
                # 创建手写笔输入任务
                task = RecognitionTask(
                    user_id=current_user.id,
                    task_uuid=task_uuid,
                    input_type="pen_input",
                    input_data=json.dumps(task_data.get("data", {})),
                    status="pending"
                )
                db.add(task)
                db.commit()
                
                responses.append(RecognitionResponse(
                    task_id=task_uuid,
                    status="pending"
                ))
            
            elif task_type == "image":
                # 处理图片任务
                image_data = task_data.get("data", {})
                file_path = image_data.get("file_path")
                
                if not file_path or not os.path.exists(file_path):
                    responses.append(RecognitionResponse(
                        task_id=task_uuid,
                        status="failed",
                        error_message="文件不存在"
                    ))
                    continue
                
                task = RecognitionTask(
                    user_id=current_user.id,
                    task_uuid=task_uuid,
                    input_type="photo",
                    input_data=file_path,
                    status="pending"
                )
                db.add(task)
                db.commit()
                
                responses.append(RecognitionResponse(
                    task_id=task_uuid,
                    status="pending"
                ))
        
        return responses
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """健康检查"""
    try:
        # 检查OCR服务
        model_info = ocr_service.get_model_info()
        
        return {
            "status": "healthy",
            "ocr_service": "available",
            "model_info": model_info,
            "timestamp": time.time()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": time.time()
        }

@router.get("/model-info")
async def get_model_info():
    """获取模型信息"""
    try:
        return ocr_service.get_model_info()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 