FROM python:3.11-bookworm

WORKDIR /app

COPY api/requirements.txt .
RUN pip install --default-timeout=100 --retries=10 -r requirements.txt

COPY api/app ./app

RUN mkdir -p /data

ENV PYTHONUNBUFFERED=1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
