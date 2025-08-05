from celery import shared_task
from app.services.ocr_service import OCRService
from app.models.database import SessionLocal, RecognitionTask
import json
import time
import logging
import os

logger = logging.getLogger(__name__)
ocr_service = OCRService()

@shared_task(bind=True, max_retries=3)
def process_pen_input_task(self, task_id: int, stroke_data: dict):
    """处理手写笔输入任务"""
    db = SessionLocal()
    task = None
    
    try:
        task = db.query(RecognitionTask).filter(RecognitionTask.id == task_id).first()
        if not task:
            raise Exception("任务不存在")
        
        task.status = "processing"
        db.commit()
        
        start_time = time.time()
        results = ocr_service.recognize_pen_input(stroke_data)
        processing_time = time.time() - start_time
        
        confidence_score = 0.0
        if results:
            confidence_score = sum(r.get('confidence', 0) for r in results) / len(results)
        
        task.recognition_result = json.dumps(results)
        task.confidence_score = confidence_score
        task.processing_time = processing_time
        task.status = "completed"
        task.completed_at = time.time()
        db.commit()
        
        logger.info(f"任务 {task_id} 处理完成")
        return {"task_id": task_id, "status": "completed", "results": results}
    
    except Exception as exc:
        logger.error(f"任务 {task_id} 处理失败: {exc}")
        if task:
            task.status = "failed"
            task.error_message = str(exc)
            db.commit()
        raise self.retry(exc=exc, countdown=60, max_retries=3)
    
    finally:
        db.close()

@shared_task(bind=True, max_retries=3)
def process_image_task(self, task_id: int, image_path: str, options: dict):
    """处理图片识别任务"""
    db = SessionLocal()
    task = None
    
    try:
        task = db.query(RecognitionTask).filter(RecognitionTask.id == task_id).first()
        if not task:
            raise Exception("任务不存在")
        
        if not os.path.exists(image_path):
            raise Exception(f"图像文件不存在: {image_path}")
        
        task.status = "processing"
        db.commit()
        
        start_time = time.time()
        results = ocr_service.recognize_text_from_file(image_path, options)
        processing_time = time.time() - start_time
        
        confidence_score = 0.0
        if results:
            confidence_score = sum(r.get('confidence', 0) for r in results) / len(results)
        
        task.recognition_result = json.dumps(results)
        task.confidence_score = confidence_score
        task.processing_time = processing_time
        task.status = "completed"
        task.completed_at = time.time()
        db.commit()
        
        logger.info(f"任务 {task_id} 处理完成")
        return {"task_id": task_id, "status": "completed", "results": results}
    
    except Exception as exc:
        logger.error(f"任务 {task_id} 处理失败: {exc}")
        if task:
            task.status = "failed"
            task.error_message = str(exc)
            db.commit()
        raise self.retry(exc=exc, countdown=60, max_retries=3)
    
    finally:
        db.close()

@shared_task
def batch_process_task(task_ids: list, batch_type: str):
    """批量处理任务"""
    results = []
    
    for task_id in task_ids:
        try:
            if batch_type == "pen_input":
                result = process_pen_input_task.delay(task_id, {})
            elif batch_type == "image":
                result = process_image_task.delay(task_id, "", {})
            
            results.append({"task_id": task_id, "status": "queued"})
        
        except Exception as e:
            results.append({"task_id": task_id, "status": "failed", "error": str(e)})
    
    return results

@shared_task
def cleanup_old_tasks():
    """清理旧任务"""
    db = SessionLocal()
    try:
        # 删除30天前的已完成任务
        from datetime import datetime, timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        
        old_tasks = db.query(RecognitionTask).filter(
            RecognitionTask.status.in_(["completed", "failed"]),
            RecognitionTask.created_at < cutoff_date
        ).all()
        
        for task in old_tasks:
            # 删除相关的上传文件
            if task.input_type == "photo" and task.input_data:
                try:
                    if os.path.exists(task.input_data):
                        os.remove(task.input_data)
                except Exception as e:
                    logger.error(f"删除文件失败: {e}")
            
            db.delete(task)
        
        db.commit()
        logger.info(f"清理了 {len(old_tasks)} 个旧任务")
    
    except Exception as e:
        logger.error(f"清理旧任务失败: {e}")
    finally:
        db.close()

@shared_task
def update_model_metrics():
    """更新模型指标"""
    try:
        # 获取模型信息
        model_info = ocr_service.get_model_info()
        
        # 这里可以添加更多的指标收集逻辑
        # 比如准确率、处理速度等
        
        logger.info("模型指标更新完成")
        return model_info
    
    except Exception as e:
        logger.error(f"更新模型指标失败: {e}")
        return None 