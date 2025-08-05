#!/bin/bash

echo "🚀 启动手写字体识别系统..."

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先安装Docker"
    exit 1
fi

# 检查Docker Compose是否安装
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose未安装，请先安装Docker Compose"
    exit 1
fi

# 创建必要的目录
echo "📁 创建必要的目录..."
mkdir -p backend/uploads docker/nginx

# 构建并启动服务
echo "🔨 构建并启动服务..."
docker-compose up --build -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务状态
echo "🔍 检查服务状态..."
docker-compose ps

# 显示服务信息
echo ""
echo "✅ 服务启动完成！"
echo ""
echo "📋 服务信息："
echo "   🌐 前端应用: http://localhost:3000"
echo "   🔧 API服务: http://localhost:8000"
echo "   📚 API文档: http://localhost:8000/docs"
echo "   💚 健康检查: http://localhost:8000/health"
echo "   🌍 Nginx代理: http://localhost:80"
echo "   🗄️  数据库: localhost:5432"
echo "   📊 Redis: localhost:6379"
echo ""
echo "🔧 管理命令："
echo "   查看日志: docker-compose logs -f"
echo "   停止服务: docker-compose down"
echo "   重启服务: docker-compose restart"
echo ""
echo "🎯 测试API："
echo "   curl http://localhost:8000/health"
echo "   curl http://localhost:8000/api/v1/recognize/health"
echo "" 