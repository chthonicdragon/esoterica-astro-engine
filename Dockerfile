FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY pyproject.toml README.md LICENSE NOTICE SOURCE.md ./
COPY astro_engine ./astro_engine
COPY scripts ./scripts
COPY ephe/.gitkeep ./ephe/.gitkeep

RUN pip install --upgrade pip && pip install .

EXPOSE 8010

CMD ["uvicorn", "astro_engine.main:app", "--host", "0.0.0.0", "--port", "8010"]
