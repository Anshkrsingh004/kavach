# Kavach image. M1: installs the package and runs the CLI smoke.
# TODO(M2): add `tesseract-ocr` system package for OCR.
# TODO(M3): switch CMD to `uvicorn kavach.api.main:create_app --factory`.
FROM python:3.12-slim

# Fast, reproducible installs with uv.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY . .

RUN uv sync --group dev

CMD ["uv", "run", "python", "scripts/run_once.py", \
     "--text", "Pay Rs 1999 security deposit to confirm your WFH job. hr@gmail.com"]
