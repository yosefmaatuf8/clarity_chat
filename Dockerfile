# --- Stage 1: Build with uv pre-installed ---
FROM ghcr.io/astral-sh/uv:python3.13-alpine AS build

# Install the project into `/app`
WORKDIR /app

COPY pyproject.toml README.md uv.lock ./
RUN uv lock

RUN uv sync --frozen --no-install-project --no-dev --no-editable
