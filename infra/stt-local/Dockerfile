# Yerel STT yedeği (P05-T03): faster-whisper, CPU, int8. Groq kotası bitince veya
# internet yokken kullanılır. Varsayılan `docker compose up` ile BAŞLAMAZ:
#   docker compose --profile stt-local up -d stt-local
# ve .env: STT_LOCAL_URL=http://stt-local:9000/v1
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DEFAULT_TIMEOUT=300 \
    HF_HOME=/models

RUN pip install "faster-whisper>=1.1" "fastapi>=0.115" "uvicorn>=0.30" "python-multipart>=0.0.9"

WORKDIR /srv
COPY server.py .

EXPOSE 9000
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "9000"]
