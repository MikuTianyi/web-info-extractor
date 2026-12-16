FROM python:3.14-slim

ENV UV_PYTHON_DOWNLOADS=never \
    UV_NO_CACHE=1 \
    PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

RUN python -m pip install --no-cache-dir uv==0.13.16
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --group dev --no-install-project

COPY README.md ./
COPY src/ src/
COPY tests/ tests/
RUN uv sync --locked --group dev

CMD ["uv", "run", "--no-sync", "pytest", "-q"]
