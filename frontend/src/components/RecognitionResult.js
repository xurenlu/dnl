import React from 'react';
import { Card, Tag, Space, Typography, Divider } from 'antd';
import { CheckCircleOutlined, InfoCircleOutlined } from '@ant-design/icons';

const { Text, Paragraph } = Typography;

const RecognitionResult = ({ results }) => {
  if (!results || results.length === 0) {
    return (
      <div className="result">
        <div style={{ textAlign: 'center', color: '#666' }}>
          <InfoCircleOutlined style={{ fontSize: '24px', marginBottom: '10px' }} />
          <p>暂无识别结果</p>
        </div>
      </div>
    );
  }

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'green';
    if (confidence >= 0.6) return 'orange';
    return 'red';
  };

  return (
    <div className="result">
      <div style={{ marginBottom: '20px' }}>
        <Text strong>识别到 {results.length} 个文本区域：</Text>
      </div>

      {results.map((result, index) => (
        <Card 
          key={index} 
          size="small" 
          style={{ marginBottom: '10px' }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
            <div style={{ flex: 1 }}>
              <Paragraph style={{ margin: 0, fontSize: '16px', fontWeight: 'bold' }}>
                {result.text}
              </Paragraph>
              
              <Space size="small">
                <Tag color={getConfidenceColor(result.confidence)}>
                  置信度: {(result.confidence * 100).toFixed(1)}%
                </Tag>
              </Space>
            </div>
          </div>
        </Card>
      ))}

      <Divider />

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <Text type="secondary">
            平均置信度: {(results.reduce((sum, r) => sum + r.confidence, 0) / results.length * 100).toFixed(1)}%
          </Text>
        </div>
        <div>
          <Text type="secondary">
            识别时间: {new Date().toLocaleTimeString()}
          </Text>
        </div>
      </div>
    </div>
  );
};

export default RecognitionResult; 