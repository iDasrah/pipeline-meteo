FROM python:3.15-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev --no-install-project

COPY src/extract.py ./

CMD ["uv", "run", "--no-sync", "extract.py"]