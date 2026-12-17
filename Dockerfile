FROM python:3.14-slim

ARG INSTALL_PYTHON_COPASI=false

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
    && pip install . \
    && if [ "$INSTALL_PYTHON_COPASI" = "true" ]; then pip install python-copasi; fi

RUN useradd --create-home --shell /bin/bash sbpipe \
    && mkdir -p /work \
    && chown -R sbpipe:sbpipe /work /opt/sbpipe

USER sbpipe
WORKDIR /work

CMD ["sbpipe", "--help"]
