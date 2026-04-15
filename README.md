uv add "bcrypt==4.0.1"

celery -A app.core.celery_setup:celery_app worker