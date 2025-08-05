import React, { useRef, useEffect, useState } from 'react';
import { Button, Space, message } from 'antd';
import { fabric } from 'fabric';
import axios from 'axios';

const HandwritingCanvas = ({ onResult, onError, setLoading }) => {
  const canvasRef = useRef(null);
  const fabricCanvasRef = useRef(null);
  const [isDrawing, setIsDrawing] = useState(false);

  useEffect(() => {
    // 初始化Fabric.js画布
    fabricCanvasRef.current = new fabric.Canvas(canvasRef.current, {
      width: 600,
      height: 400,
      backgroundColor: 'white',
      isDrawingMode: true,
      brush: {
        width: 3,
        color: '#000000'
      }
    });

    // 设置画笔
    fabricCanvasRef.current.freeDrawingBrush.width = 3;
    fabricCanvasRef.current.freeDrawingBrush.color = '#000000';

    return () => {
      if (fabricCanvasRef.current) {
        fabricCanvasRef.current.dispose();
      }
    };
  }, []);

  const clearCanvas = () => {
    if (fabricCanvasRef.current) {
      fabricCanvasRef.current.clear();
      fabricCanvasRef.current.backgroundColor = 'white';
      fabricCanvasRef.current.renderAll();
    }
  };

  const recognizeHandwriting = async () => {
    if (!fabricCanvasRef.current) {
      onError('画布未初始化');
      return;
    }

    // 检查是否有内容
    if (fabricCanvasRef.current.isEmpty()) {
      message.warning('请先在手写板上书写内容');
      return;
    }

    setLoading(true);

    try {
      // 将画布转换为图像数据
      const dataURL = fabricCanvasRef.current.toDataURL({
        format: 'png',
        quality: 1
      });

      // 提取base64数据
      const base64Data = dataURL.split(',')[1];

      // 调用识别API
      const response = await axios.post('/api/v1/recognize/image', {
        image: base64Data,
        language: 'zh-CN',
        detect_tables: true,
        detect_math: false
      }, {
        headers: {
          'Content-Type': 'application/json'
        }
      });

      if (response.data && response.data.results) {
        onResult(response.data.results);
      } else {
        onError('识别结果为空');
      }
    } catch (error) {
      console.error('识别失败:', error);
      onError(error.response?.data?.detail || '识别失败，请重试');
    } finally {
      setLoading(false);
    }
  };

  const changeBrushSize = (size) => {
    if (fabricCanvasRef.current) {
      fabricCanvasRef.current.freeDrawingBrush.width = size;
    }
  };

  const changeBrushColor = (color) => {
    if (fabricCanvasRef.current) {
      fabricCanvasRef.current.freeDrawingBrush.color = color;
    }
  };

  return (
    <div>
      <div style={{ marginBottom: '20px' }}>
        <Space>
          <Button onClick={clearCanvas} type="default">
            清除画布
          </Button>
          <Button onClick={recognizeHandwriting} type="primary">
            开始识别
          </Button>
        </Space>
        
        <div style={{ marginTop: '10px' }}>
          <Space>
            <span>画笔大小:</span>
            <Button size="small" onClick={() => changeBrushSize(2)}>细</Button>
            <Button size="small" onClick={() => changeBrushSize(3)}>中</Button>
            <Button size="small" onClick={() => changeBrushSize(5)}>粗</Button>
          </Space>
          
          <Space style={{ marginLeft: '20px' }}>
            <span>画笔颜色:</span>
            <Button 
              size="small" 
              style={{ backgroundColor: '#000000', color: 'white' }}
              onClick={() => changeBrushColor('#000000')}
            >
              黑
            </Button>
            <Button 
              size="small" 
              style={{ backgroundColor: '#0000FF', color: 'white' }}
              onClick={() => changeBrushColor('#0000FF')}
            >
              蓝
            </Button>
            <Button 
              size="small" 
              style={{ backgroundColor: '#FF0000', color: 'white' }}
              onClick={() => changeBrushColor('#FF0000')}
            >
              红
            </Button>
          </Space>
        </div>
      </div>

      <div className="canvas-container">
        <canvas ref={canvasRef} className="canvas" />
      </div>

      <div style={{ marginTop: '10px', fontSize: '14px', color: '#666' }}>
        <p>💡 提示：在手写板上书写中文或英文，然后点击"开始识别"按钮</p>
      </div>
    </div>
  );
};

export default HandwritingCanvas; 