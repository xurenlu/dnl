# 手写字体识别系统

一个基于深度学习的手写字体识别系统，支持手写笔输入和图片识别，能够准确识别中英文手写内容。

## 🚀 功能特性

- **多模态输入**: 支持手写笔输入和图片上传
- **高精度识别**: 基于PaddleOCR的中文手写识别
- **实时处理**: 快速响应，处理时间<2秒
- **跨平台支持**: Web、移动端、桌面端
- **用户友好**: 直观的界面和实时反馈
- **历史管理**: 识别历史记录和结果管理
- **API支持**: 完整的RESTful API接口
- **用户认证**: JWT令牌和API密钥认证
- **异步处理**: Celery后台任务处理

## 📋 系统要求

- **操作系统**: macOS 10.15+, Ubuntu 18.04+, Windows 10+
- **内存**: 最低 8GB，推荐 16GB+
- **存储**: 至少 10GB 可用空间
- **软件**: Python 3.9+, Node.js 16+, Docker 20.10+

## 🛠️ 技术栈

### 后端
- **框架**: FastAPI
- **数据库**: PostgreSQL + Redis
- **OCR引擎**: PaddleOCR
- **消息队列**: Celery + Redis
- **容器化**: Docker

### 前端
- **框架**: React 18
- **UI库**: Ant Design
- **画布**: Fabric.js
- **HTTP客户端**: Axios

### AI/ML
- **深度学习**: PyTorch
- **图像处理**: OpenCV, PIL
- **文本处理**: NLTK, spaCy
- **模型部署**: TorchServe

## 🚀 快速开始

### 1. 克隆项目
```bash
git clone <repository-url>
cd handwriting-recognition
```

### 2. 使用 Docker 启动（推荐）
```bash
# 启动所有服务
./start.sh

# 或者手动启动
docker-compose up --build -d
```

### 3. 访问应用
- **前端应用**: http://localhost:3000
- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

### 4. 本地开发环境
```bash
# 启动数据库
docker-compose up -d database redis

# 后端开发
cd backend
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
uvicorn main:app --reload

# 启动Celery工作进程
celery -A app.core.celery_app worker --loglevel=info

# 启动Celery定时任务
celery -A app.core.celery_app beat --loglevel=info

# 前端开发
cd frontend
npm install
npm start
```

## 📖 使用指南

### Web界面使用

1. **手写输入识别**
   - 打开 http://localhost:3000
   - 选择"手写输入"标签
   - 在手写板上书写文字
   - 点击"开始识别"按钮

2. **图片识别**
   - 选择"图片上传"标签
   - 上传包含手写文字的图片
   - 选择识别选项（表格检测、数学公式检测）
   - 点击"开始识别"按钮

### API接口使用

#### 用户认证
```bash
# 注册用户
curl -X POST "http://localhost:8000/api/v1/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123"
  }'

# 用户登录
curl -X POST "http://localhost:8000/api/v1/users/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "password123"
  }'
```

#### 手写笔输入识别
```bash
curl -X POST "http://localhost:8000/api/v1/recognize/pen-input" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{
    "stroke_data": [
      {
        "points": [
          {"x": 100, "y": 200, "pressure": 0.8, "timestamp": 1234567890}
        ]
      }
    ],
    "canvas_width": 800,
    "canvas_height": 600
  }'
```

#### 图片识别
```bash
curl -X POST "http://localhost:8000/api/v1/recognize/image" \
  -H "Authorization: Bearer <token>" \
  -F "image=@handwriting.jpg" \
  -F "language=zh-CN" \
  -F "detect_tables=true"
```

#### 获取识别结果
```bash
curl -X GET "http://localhost:8000/api/v1/recognize/tasks/{task_id}/result" \
  -H "Authorization: Bearer <token>"
```

## 🏗️ 项目结构

```
handwriting-recognition/
├── backend/                 # 后端服务
│   ├── app/
│   │   ├── api/            # API路由
│   │   ├── core/           # 核心配置
│   │   ├── models/         # 数据模型
│   │   ├── services/       # 业务服务
│   │   └── tasks/          # Celery任务
│   ├── main.py             # 应用入口
│   ├── requirements.txt     # Python依赖
│   └── Dockerfile          # 后端镜像
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── components/     # React组件
│   │   ├── pages/          # 页面组件
│   │   └── App.js          # 主应用
│   ├── package.json        # Node.js依赖
│   └── Dockerfile          # 前端镜像
├── docker/                 # Docker配置
│   └── nginx/              # Nginx配置
├── doc/                    # 项目文档
├── docker-compose.yml      # 服务编排
└── start.sh               # 启动脚本
```

## 🔧 配置说明

### 环境变量
复制 `backend/env.example` 为 `backend/.env` 并修改配置：

```bash
# 数据库配置
DATABASE_URL=postgresql://user:password@localhost:5432/handwriting_recognition

# Redis配置
REDIS_URL=redis://localhost:6379

# JWT密钥（生产环境必须修改）
SECRET_KEY=your-secret-key-here-change-in-production

# OCR配置
OCR_DEVICE=cpu  # 或 cuda
OCR_CONFIDENCE_THRESHOLD=0.5
```

### 数据库初始化
```bash
# 进入后端容器
docker-compose exec backend bash

# 创建数据库表
python -c "from app.models.database import create_tables; create_tables()"
```

## 🧪 测试

### 后端测试
```bash
cd backend
pytest tests/ -v
```

### 前端测试
```bash
cd frontend
npm test
```

### API测试
```bash
# 健康检查
curl http://localhost:8000/health

# 模型信息
curl http://localhost:8000/api/v1/recognize/model-info
```

## 📊 监控和日志

### 查看日志
```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f celery_worker
```

### 监控指标
- **应用健康**: http://localhost:8000/health
- **API文档**: http://localhost:8000/docs
- **服务状态**: `docker-compose ps`

## 🚀 部署

### 生产环境部署
```bash
# 构建生产镜像
docker-compose -f docker-compose.prod.yml build

# 启动生产服务
docker-compose -f docker-compose.prod.yml up -d
```

### 环境变量配置
生产环境请修改以下配置：
- `SECRET_KEY`: 使用强随机密钥
- `DEBUG`: 设置为 `false`
- `DATABASE_URL`: 使用生产数据库
- `OCR_DEVICE`: 根据硬件配置选择

## 🤝 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📝 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) - 优秀的OCR引擎
- [FastAPI](https://fastapi.tiangolo.com/) - 现代Python Web框架
- [React](https://reactjs.org/) - 用户界面库
- [Ant Design](https://ant.design/) - 企业级UI设计语言

## 📞 支持

如果您遇到问题或有建议，请：
1. 查看 [文档](doc/)
2. 搜索 [Issues](../../issues)
3. 创建新的 [Issue](../../issues/new)

---

**手写字体识别系统** - 让手写识别更简单、更准确！ 