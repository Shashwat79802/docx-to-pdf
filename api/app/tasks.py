from celery import Celery
from .config import settings

celery = Celery(
    "tasks",
    broker=settings.BROKER_URL,
    backend=settings.CELERY_BACKEND,
)
celery.conf.task_routes = {"app.tasks.*": {"queue": "conversion"}}

from . import tasks_impl
