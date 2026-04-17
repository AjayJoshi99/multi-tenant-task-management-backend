uv add "bcrypt==4.0.1"

celery -A app.core.celery_setup:celery_app worker


python -m pytest app/tests/test_routes/test_auth_routes.py -v

python -m pytest app/tests/test_services/test_auth_services.py -v

python -m pytest app/tests/test_repository/test_auth_repository.py -v

python -m pytest app/tests/test_services/test_manager_services.py

python -m pytest app/tests/test_repository/test_manager_repository.py -v



python -m pytest --cov=app