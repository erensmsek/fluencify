# İçerik araçları (TTS, grafik): docker compose --profile tools run --rm tools python tools/<araç>.py …
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY requirements-tools.txt /tmp/requirements-tools.txt
RUN pip install -r /tmp/requirements-tools.txt

WORKDIR /repo
