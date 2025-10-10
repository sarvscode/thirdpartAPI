FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# System deps (optional, keep minimal)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy source
COPY app /app/app
COPY training /app/training
COPY data /app/data
COPY models /app/models

ENV MODEL_PATH=/app/models/model.joblib \
    MODEL_VERSION=v1 \
    DATA_PATH=/app/data/sample.csv \
    MODEL_DIR=/app/models

EXPOSE 5000

CMD ["python", "-m", "app.main"]
