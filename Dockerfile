# syntax=docker/dockerfile:1.6

# --- builder stage -----------------------------------------------------------
FROM python:3.12-alpine AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

# Build-time deps: Pillow (libjpeg/zlib) and cairosvg (cairo, via its
# CFFI binding to libcairo). We install compilers in the builder stage
# only — the final stage gets the shared libs without the toolchain.
RUN apk add --no-cache \
        build-base \
        libjpeg-turbo-dev \
        zlib-dev \
        cairo-dev \
        cairo

COPY pyproject.toml README.md LICENSE ./
COPY src ./src

RUN pip install --no-cache-dir --prefix=/install ".[dev]" \
    && find /install -name "__pycache__" -type d -exec rm -rf {} + \
    && find /install -name "*.dist-info" -type d -exec rm -rf {} + \
    && find /install -name "tests" -type d -exec rm -rf {} +

# --- final stage -------------------------------------------------------------
FROM python:3.12-alpine AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH=/usr/local/bin:$PATH \
    PYTEST_ADDOPTS="--rootdir=/app /app/tests"

# Runtime shared libs only — no -dev headers, no compilers.
RUN apk add --no-cache \
        libjpeg-turbo \
        zlib \
        cairo

COPY --from=builder /install /usr/local

WORKDIR /app
COPY src ./src
COPY tests ./tests
COPY pyproject.toml README.md LICENSE ./

RUN adduser -D -s /bin/sh runner \
    && mkdir -p /work \
    && chown -R runner:runner /app /work
USER runner

WORKDIR /work

ENTRYPOINT ["favicongen"]
CMD ["--help"]
