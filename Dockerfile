FROM python:3.10.12

WORKDIR /app

RUN pip install uv  

COPY uv.lock .

COPY pyproject.toml .

RUN uv sync

COPY . .

CMD ["uv", "run", "python", "run.py", "--host", "0.0.0.0", "--port", "8000"]

