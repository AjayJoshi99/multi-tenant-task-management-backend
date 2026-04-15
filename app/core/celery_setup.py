from celery import Celery 

from app.core.config import settings


celery_app = Celery(
    "celery app",
    broker=settings.CELERY_BROKER,
    backend=settings.CELERY_BACKEND,
)

celery_app.autodiscover_tasks(['app.utils'], related_name='send_mail_celery')
