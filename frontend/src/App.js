import React, { useState } from 'react';
import './App.css';
import HandwritingCanvas from './components/HandwritingCanvas';
import ImageUpload from './components/ImageUpload';
import RecognitionResult from './components/RecognitionResult';
import { Button, Tabs, message } from 'antd';

const { TabPane } = Tabs;

function App() {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('1');

  const handleRecognitionResult = (newResults) => {
    setResults(newResults);
    message.success('识别完成！');
  };

  const handleError = (error) => {
    message.error(`识别失败: ${error}`);
  };

  const clearResults = () => {
    setResults([]);
    message.info('结果已清除');
  };

  return (
    <div className="app">
      <div className="container">
        <div className="header">
          <h1>手写字体识别系统</h1>
          <p>基于深度学习的中文手写识别</p>
        </div>

        <div className="card">
          <Tabs activeKey={activeTab} onChange={setActiveTab}>
            <TabPane tab="手写输入" key="1">
              <HandwritingCanvas 
                onResult={handleRecognitionResult}
                onError={handleError}
                setLoading={setLoading}
              />
            </TabPane>
            <TabPane tab="图片上传" key="2">
              <ImageUpload 
                onResult={handleRecognitionResult}
                onError={handleError}
                setLoading={setLoading}
              />
            </TabPane>
          </Tabs>
        </div>

        {results.length > 0 && (
          <div className="card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
              <h2>识别结果</h2>
              <Button onClick={clearResults} type="default">
                清除结果
              </Button>
            </div>
            <RecognitionResult results={results} />
          </div>
        )}

        {loading && (
          <div className="loading">
            <div>正在识别中，请稍候...</div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App; 