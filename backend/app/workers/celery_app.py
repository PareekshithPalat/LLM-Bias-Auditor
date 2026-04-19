from celery import Celery

from app.core.config import settings

celery_app = Celery("bias_auditor", broker=settings.redis_url, backend=settings.result_backend)
celery_app.conf.update(task_track_started=True, task_serializer="json", result_serializer="json")

# Import task modules so Celery registers them before the worker starts consuming jobs.
import app.workers.tasks  # noqa: F401
