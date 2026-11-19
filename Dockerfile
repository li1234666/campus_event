FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt requirements-server.txt ./
RUN pip install -r requirements-server.txt

COPY . .
RUN mkdir -p /app/data

EXPOSE 8000

CMD ["sh", "-c", "python scripts/init_db.py && exec gunicorn --workers 2 --threads 4 --bind 0.0.0.0:8000 --access-logfile - wsgi:app"]
