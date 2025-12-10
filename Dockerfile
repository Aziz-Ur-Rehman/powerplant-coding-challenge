# Dockerfile (place at repo root)
FROM python:3.11-slim

# Prevent Python from writing .pyc files and buffering stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1 \
    PIP_NO_CACHE_DIR=1

# Install build deps required by poetry and common build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl ca-certificates \
  && rm -rf /var/lib/apt/lists/*

# Install Poetry (installer script)
RUN curl -sSL https://install.python-poetry.org | python3 -

# Ensure poetry binary is on PATH for non-interactive RUNs
ENV PATH="/root/.local/bin:${PATH}"

WORKDIR /app

# Copy only dependency defs first (speeds up rebuild caching)
COPY pyproject.toml poetry.lock* /app/

# Install dependencies (no root package install) — uses system Python env (POETRY_VIRTUALENVS_CREATE=false)
RUN poetry install --no-root --no-interaction --no-ansi

# Copy rest of the repository
COPY . /app

# Expose the port your app will run on
EXPOSE 8888

# Use a non-root user if desired (optional)
# RUN useradd --create-home appuser && chown -R appuser /app
# USER appuser

# Final command: run uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8888"]
