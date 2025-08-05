.PHONY: help dev prod stop clean test build logs

# 默认目标
help:
	@echo "手写字体识别系统 - 开发工具"
	@echo ""
	@echo "可用命令:"
	@echo "  dev      - 启动开发环境"
	@echo "  prod     - 启动生产环境"
	@echo "  stop     - 停止所有服务"
	@echo "  clean    - 清理所有容器和数据"
	@echo "  test     - 运行系统测试"
	@echo "  build    - 构建所有镜像"
	@echo "  logs     - 查看服务日志"
	@echo "  status   - 查看服务状态"
	@echo "  shell    - 进入后端容器"
	@echo "  db       - 进入数据库容器"
	@echo "  frontend - 进入前端容器"

# 开发环境
dev:
	@echo "🚀 启动开发环境..."
	@./start.sh

# 生产环境
prod:
	@echo "🚀 启动生产环境..."
	@docker-compose -f docker-compose.prod.yml up --build -d
	@echo "✅ 生产环境启动完成"

# 停止服务
stop:
	@echo "🛑 停止所有服务..."
	@docker-compose down
	@echo "✅ 服务已停止"

# 清理环境
clean:
	@echo "🧹 清理所有容器和数据..."
	@docker-compose down -v --remove-orphans
	@docker system prune -f
	@echo "✅ 清理完成"

# 运行测试
test:
	@echo "🧪 运行系统测试..."
	@python test_system.py

# 构建镜像
build:
	@echo "🔨 构建所有镜像..."
	@docker-compose build --no-cache
	@echo "✅ 镜像构建完成"

# 查看日志
logs:
	@echo "📋 查看服务日志..."
	@docker-compose logs -f

# 查看状态
status:
	@echo "📊 服务状态:"
	@docker-compose ps

# 进入后端容器
shell:
	@echo "🐚 进入后端容器..."
	@docker-compose exec backend bash

# 进入数据库容器
db:
	@echo "🗄️ 进入数据库容器..."
	@docker-compose exec database psql -U user -d handwriting_recognition

# 进入前端容器
frontend:
	@echo "🌐 进入前端容器..."
	@docker-compose exec frontend sh

# 重启服务
restart:
	@echo "🔄 重启所有服务..."
	@docker-compose restart
	@echo "✅ 服务已重启"

# 更新依赖
update:
	@echo "📦 更新依赖..."
	@docker-compose exec backend pip install -r requirements.txt --upgrade
	@docker-compose exec frontend npm update
	@echo "✅ 依赖更新完成"

# 数据库迁移
migrate:
	@echo "🗄️ 执行数据库迁移..."
	@docker-compose exec backend python -c "from app.models.database import create_tables; create_tables()"
	@echo "✅ 数据库迁移完成"

# 备份数据库
backup:
	@echo "💾 备份数据库..."
	@docker-compose exec database pg_dump -U user handwriting_recognition > backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "✅ 数据库备份完成"

# 恢复数据库
restore:
	@echo "📥 恢复数据库..."
	@if [ -z "$(file)" ]; then echo "请指定备份文件: make restore file=backup.sql"; exit 1; fi
	@docker-compose exec -T database psql -U user handwriting_recognition < $(file)
	@echo "✅ 数据库恢复完成"

# 性能测试
benchmark:
	@echo "⚡ 运行性能测试..."
	@docker-compose exec backend python -m pytest tests/test_performance.py -v

# 代码格式化
format:
	@echo "🎨 格式化代码..."
	@docker-compose exec backend black .
	@docker-compose exec frontend npm run format
	@echo "✅ 代码格式化完成"

# 代码检查
lint:
	@echo "🔍 代码检查..."
	@docker-compose exec backend flake8 .
	@docker-compose exec frontend npm run lint
	@echo "✅ 代码检查完成" 