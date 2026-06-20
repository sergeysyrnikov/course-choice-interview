# Base image with uv
FROM ghcr.io/astral-sh/uv:python3.14-bookworm

# Set working directory
WORKDIR /app

# ENVS
ENV PYTHONPATH=/app \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"

# Copy project files
COPY . /app

# Install dependencies (uv will create .venv)
RUN uv sync --frozen --no-dev

# Expose port
EXPOSE 8000

# Command to run the application in production mode
CMD ["uv", "run", "uvicorn", "app.app:app", "--host", "0.0.0.0", "--port", "8000"]
