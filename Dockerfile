# Kavach API image (FastAPI + Telegram webhook).
FROM python:3.12-slim

# uv for fast, reproducible installs.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1

# System deps: Tesseract for screenshot OCR.
RUN apt-get update \
    && apt-get install -y --no-install-recommends tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . .

# Runtime extras (no dev group in the image).
RUN uv sync --extra api --extra tools --extra rag --extra ocr

EXPOSE 8000
CMD ["uv", "run", "uvicorn", "kavach.api.main:create_app", \
     "--factory", "--host", "0.0.0.0", "--port", "8000"]
