FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1
ENV ENABLE_VECTOR_SEARCH=false
ENV ENABLE_ES_SEARCH=false

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential && \
    rm -rf /var/lib/apt/lists/*

COPY requirements-lite.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["sh", "-c", "python -m uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
