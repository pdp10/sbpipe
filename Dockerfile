FROM python:3.14-slim AS base

LABEL org.opencontainers.image.title="SBpipe" \
      org.opencontainers.image.description="Pipelines for systems modelling of biological networks" \
      org.opencontainers.image.source="https://github.com/pdp10/sbpipe" \
      org.opencontainers.image.licenses="LGPL-3.0-or-later" \
      org.opencontainers.image.version="5.0.0"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    MPLBACKEND=Agg

# procps provides `ps`, required by Nextflow process metrics inside containers
RUN apt-get update \
    && apt-get install -y --no-install-recommends procps \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/sbpipe
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
COPY workflows ./workflows

RUN pip install --upgrade pip \
    && pip install .

RUN useradd --create-home --shell /bin/bash sbpipe \
    && mkdir -p /work \
    && chown -R sbpipe:sbpipe /work /opt/sbpipe

# Optional COPASI-enabled image:
#   docker build --target copasi -t sbpipe:5.0.0-copasi .
FROM base AS copasi

ARG COPASI_VERSION=4.44.295
ARG COPASI_BUILD=295

USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl \
    && curl -fsSL "https://github.com/copasi/COPASI/releases/download/Build-${COPASI_BUILD}/COPASI-${COPASI_VERSION}-Linux-64bit.tar.gz" \
        -o /tmp/copasi.tar.gz \
    && mkdir -p /opt/copasi \
    && tar -xzf /tmp/copasi.tar.gz -C /opt/copasi --strip-components=1 \
    && ln -sf /opt/copasi/bin/CopasiSE /usr/local/bin/CopasiSE \
    && rm -f /tmp/copasi.tar.gz \
    && pip install python-copasi \
    && apt-get purge -y curl \
    && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/*

USER sbpipe
WORKDIR /work
CMD ["sbpipe", "--help"]

# Default runtime image (lightweight, pure Python + Nextflow-ready)
FROM base AS runtime

USER sbpipe
WORKDIR /work
CMD ["sbpipe", "--help"]
