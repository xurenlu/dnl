import cv2
import numpy as np
from PIL import Image
import paddleocr
from typing import List, Dict, Any, Optional
import json
import base64
import io
import os
import logging
from ..core.config import settings

logger = logging.getLogger(__name__)

class OCRService:
    def __init__(self):
        """初始化OCR服务"""
        try:
            # 初始化PaddleOCR
            self.ocr = paddleocr.PaddleOCR(
                use_angle_cls=True,
                lang='ch',
                use_gpu=settings.OCR_DEVICE == "cuda",
                # 手写识别优化参数
                det_db_thresh=0.3,
                det_db_box_thresh=0.5,
                det_db_unclip_ratio=1.8,
                rec_char_dict_path='./dict/chinese_handwriting_dict.txt'
            )
            logger.info("PaddleOCR初始化成功")
        except Exception as e:
            logger.error(f"PaddleOCR初始化失败: {e}")
            raise
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """图像预处理"""
        try:
            # 转换为灰度图
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # 去噪
            denoised = cv2.fastNlMeansDenoising(gray)
            
            # 自适应二值化
            binary = cv2.adaptiveThreshold(
                denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
            
            # 倾斜校正
            corrected = self._correct_skew(binary)
            
            return corrected
        
        except Exception as e:
            logger.error(f"图像预处理失败: {e}")
            raise
    
    def _correct_skew(self, image: np.ndarray) -> np.ndarray:
        """倾斜校正"""
        try:
            # 边缘检测
            edges = cv2.Canny(image, 50, 150, apertureSize=3)
            
            # Hough变换检测直线
            lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=100)
            
            if lines is not None:
                angles = []
                for rho, theta in lines[:10]:  # 取前10条线
                    angle = theta * 180 / np.pi
                    if angle < 45:
                        angles.append(angle)
                    elif angle > 135:
                        angles.append(angle - 180)
                
                if angles:
                    median_angle = np.median(angles)
                    # 旋转校正
                    height, width = image.shape
                    center = (width // 2, height // 2)
                    rotation_matrix = cv2.getRotationMatrix2D(center, median_angle, 1.0)
                    corrected = cv2.warpAffine(image, rotation_matrix, (width, height))
                    return corrected
            
            return image
        
        except Exception as e:
            logger.error(f"倾斜校正失败: {e}")
            return image
    
    def recognize_text(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """文本识别"""
        try:
            # 预处理
            processed_image = self.preprocess_image(image)
            
            # OCR识别
            result = self.ocr.ocr(processed_image, cls=True)
            
            # 格式化结果
            text_results = []
            if result and result[0]:
                for line in result[0]:
                    if line:
                        bbox, (text, confidence) = line
                        if confidence >= settings.OCR_CONFIDENCE_THRESHOLD:
                            text_results.append({
                                'text': text,
                                'confidence': confidence,
                                'bbox': bbox.tolist() if hasattr(bbox, 'tolist') else bbox
                            })
            
            logger.info(f"识别完成，共识别 {len(text_results)} 个文本区域")
            return text_results
        
        except Exception as e:
            logger.error(f"文本识别失败: {e}")
            raise
    
    def recognize_pen_input(self, stroke_data: List[Dict]) -> List[Dict[str, Any]]:
        """手写笔输入识别"""
        try:
            # 将笔画数据转换为图像
            canvas_width = 800
            canvas_height = 600
            
            # 创建空白图像
            image = np.ones((canvas_height, canvas_width), dtype=np.uint8) * 255
            
            # 绘制笔画
            for stroke in stroke_data:
                points = stroke.get('points', [])
                if len(points) > 1:
                    for i in range(len(points) - 1):
                        pt1 = (int(points[i]['x']), int(points[i]['y']))
                        pt2 = (int(points[i+1]['x']), int(points[i+1]['y']))
                        cv2.line(image, pt1, pt2, 0, 2)
            
            # 识别文本
            return self.recognize_text(image)
        
        except Exception as e:
            logger.error(f"手写笔输入识别失败: {e}")
            raise
    
    def recognize_text_from_file(self, file_path: str, options: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """从文件识别文本"""
        try:
            # 读取图像
            image = cv2.imread(file_path)
            if image is None:
                raise ValueError(f"无法读取图像文件: {file_path}")
            
            # 应用选项
            if options:
                if options.get('preprocessing', True):
                    image = self.preprocess_image(image)
                if options.get('deskew', True):
                    image = self._correct_skew(image)
            
            # 识别文本
            return self.recognize_text(image)
        
        except Exception as e:
            logger.error(f"文件识别失败: {e}")
            raise
    
    def recognize_text_from_base64(self, base64_data: str) -> List[Dict[str, Any]]:
        """从base64数据识别文本"""
        try:
            # 解码base64数据
            image_data = base64.b64decode(base64_data)
            image_array = np.frombuffer(image_data, np.uint8)
            image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
            
            if image is None:
                raise ValueError("无效的图像数据")
            
            # 识别文本
            return self.recognize_text(image)
        
        except Exception as e:
            logger.error(f"Base64识别失败: {e}")
            raise
    
    def batch_recognize(self, images: List[np.ndarray]) -> List[List[Dict[str, Any]]]:
        """批量识别"""
        try:
            results = []
            for i, image in enumerate(images):
                try:
                    result = self.recognize_text(image)
                    results.append(result)
                except Exception as e:
                    logger.error(f"批量识别中第{i}个图像处理失败: {e}")
                    results.append([])
            
            return results
        
        except Exception as e:
            logger.error(f"批量识别失败: {e}")
            raise
    
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        return {
            "model_name": "PaddleOCR",
            "version": "2.7.0",
            "language": "chinese",
            "device": settings.OCR_DEVICE,
            "confidence_threshold": settings.OCR_CONFIDENCE_THRESHOLD
        } 