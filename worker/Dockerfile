# Etapa 1: build das dependências
FROM python:3.13-slim AS builder

# Evita criar .pyc e melhora logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_DEFAULT_TIMEOUT=100

WORKDIR /app

# # Instala dependências de build necessárias
# RUN apt-get update \
#     && apt-get install -y --no-install-recommends \
#     build-essential \
#     gcc \
#     && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml .

RUN pip install --upgrade pip
RUN pip install --prefix=/install .

FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=.

WORKDIR /app

COPY --from=builder /install /usr/local

COPY worker ./worker

RUN useradd -m appuser
USER appuser

CMD ["python", "worker/infra/rabbitmq/client.py"]
