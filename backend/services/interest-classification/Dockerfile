FROM python:3.12-slim
WORKDIR /app
ENV PYTHONPATH=/app/libs/eventing:/app \
    PYTHONUNBUFFERED=1

COPY backend/libs/eventing ./libs/eventing
COPY backend/services/interest-classification/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/services/interest-classification/app ./app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
