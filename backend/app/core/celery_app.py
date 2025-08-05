from celery import Celery
from celery.schedules import crontab
import os
from .config import settings

# 创建Celery实例
celery_app = Celery(
    "handwriting_recognition",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks.recognition_tasks"]
)

# 配置
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=settings.CELERY_TASK_TIME_LIMIT,
    task_soft_time_limit=settings.CELERY_TASK_SOFT_TIME_LIMIT,
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)

# 定时任务配置
celery_app.conf.beat_schedule = {
    "cleanup-old-tasks": {
        "task": "app.tasks.recognition_tasks.cleanup_old_tasks",
        "schedule": crontab(hour=2, minute=0),  # 每天凌晨2点执行
    },
    "update-model-metrics": {
        "task": "app.tasks.recognition_tasks.update_model_metrics",
        "schedule": crontab(minute="*/30"),  # 每30分钟执行
    },
} 