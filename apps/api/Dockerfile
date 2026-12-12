FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    RUFF_CACHE_DIR=/tmp/ruff_cache \
    MYPY_CACHE_DIR=/tmp/mypy_cache \
    COVERAGE_FILE=/tmp/.coverage
WORKDIR /app

RUN addgroup --system app && adduser --system --ingroup app app

FROM base AS dev
COPY pyproject.toml ./
COPY src ./src
RUN pip install --upgrade pip && pip install -e '.[dev]'
COPY alembic.ini ./alembic.ini
COPY alembic ./alembic
RUN chown -R app:app /app
USER app
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=5s --retries=5 CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health/live')" || exit 1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

FROM base AS prod
COPY pyproject.toml ./
COPY src ./src
RUN pip install --upgrade pip && pip install .
COPY alembic.ini ./alembic.ini
COPY alembic ./alembic
RUN chown -R app:app /app
USER app
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=5s --retries=5 CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health/live')" || exit 1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
