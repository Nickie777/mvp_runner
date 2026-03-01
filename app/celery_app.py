from celery import Celery

# app/celery_app.py
celery = Celery(
    "mvp_runner",
    broker="redis://localhost:6379/0",  # глобальный брокер
    backend="redis://localhost:6379/1", # глобальное хранилище результатов
)

celery.conf.update(
    task_track_started=True,
)

# ВАЖНО — автопоиск задач
celery.autodiscover_tasks(["app"])

# Импорт твоих задач, чтобы Celery их видел
import app.tasks