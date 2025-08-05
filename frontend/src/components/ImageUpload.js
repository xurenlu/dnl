import React, { useState } from 'react';
import { Upload, Button, Space, message, Image, Checkbox } from 'antd';
import { UploadOutlined, EyeOutlined } from '@ant-design/icons';
import axios from 'axios';

const { Dragger } = Upload;

const ImageUpload = ({ onResult, onError, setLoading }) => {
  const [fileList, setFileList] = useState([]);
  const [previewVisible, setPreviewVisible] = useState(false);
  const [previewImage, setPreviewImage] = useState('');
  const [detectTables, setDetectTables] = useState(true);
  const [detectMath, setDetectMath] = useState(false);

  const uploadProps = {
    name: 'image',
    multiple: false,
    fileList,
    beforeUpload: (file) => {
      const isImage = file.type.startsWith('image/');
      if (!isImage) {
        message.error('只能上传图片文件！');
        return false;
      }
      
      const isLt10M = file.size / 1024 / 1024 < 10;
      if (!isLt10M) {
        message.error('图片大小不能超过10MB！');
        return false;
      }
      
      return false; // 阻止自动上传
    },
    onChange: (info) => {
      setFileList(info.fileList.slice(-1)); // 只保留最新的一张图片
    },
    onRemove: () => {
      setFileList([]);
    }
  };

  const handlePreview = async (file) => {
    if (!file.url && !file.preview) {
      file.preview = await getBase64(file.originFileObj);
    }
    setPreviewImage(file.url || file.preview);
    setPreviewVisible(true);
  };

  const getBase64 = (file) => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.readAsDataURL(file);
      reader.onload = () => resolve(reader.result);
      reader.onerror = error => reject(error);
    });
  };

  const recognizeImage = async () => {
    if (fileList.length === 0) {
      message.warning('请先选择一张图片');
      return;
    }

    setLoading(true);

    try {
      const file = fileList[0].originFileObj;
      const formData = new FormData();
      formData.append('image', file);
      formData.append('language', 'zh-CN');
      formData.append('detect_tables', detectTables);
      formData.append('detect_math', detectMath);

      const response = await axios.post('/api/v1/recognize/image', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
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

  const clearFiles = () => {
    setFileList([]);
    message.info('已清除选择的图片');
  };

  return (
    <div>
      <div style={{ marginBottom: '20px' }}>
        <Space direction="vertical" style={{ width: '100%' }}>
          <div>
            <Checkbox 
              checked={detectTables} 
              onChange={(e) => setDetectTables(e.target.checked)}
            >
              检测表格
            </Checkbox>
            <Checkbox 
              checked={detectMath} 
              onChange={(e) => setDetectMath(e.target.checked)}
              style={{ marginLeft: '20px' }}
            >
              检测数学公式
            </Checkbox>
          </div>
          
          <Space>
            <Button 
              onClick={recognizeImage} 
              type="primary" 
              disabled={fileList.length === 0}
            >
              开始识别
            </Button>
            <Button onClick={clearFiles} type="default">
              清除图片
            </Button>
          </Space>
        </Space>
      </div>

      <Dragger {...uploadProps} style={{ marginBottom: '20px' }}>
        <p className="ant-upload-drag-icon">
          <UploadOutlined />
        </p>
        <p className="ant-upload-text">点击或拖拽图片到此区域上传</p>
        <p className="ant-upload-hint">
          支持 JPG、PNG、BMP、TIFF 格式，文件大小不超过 10MB
        </p>
      </Dragger>

      {fileList.length > 0 && (
        <div style={{ marginTop: '20px' }}>
          <h4>预览图片：</h4>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <Image
              width={200}
              src={fileList[0].url || fileList[0].preview}
              alt="预览图片"
            />
            <Button 
              icon={<EyeOutlined />} 
              onClick={() => handlePreview(fileList[0])}
            >
              查看大图
            </Button>
          </div>
        </div>
      )}

      {previewVisible && (
        <Image
          style={{ display: 'none' }}
          preview={{
            visible: previewVisible,
            onVisibleChange: setPreviewVisible,
          }}
          src={previewImage}
        />
      )}

      <div style={{ marginTop: '10px', fontSize: '14px', color: '#666' }}>
        <p>💡 提示：上传包含手写文字的图片，系统将自动识别其中的文字内容</p>
      </div>
    </div>
  );
};

export default ImageUpload; 