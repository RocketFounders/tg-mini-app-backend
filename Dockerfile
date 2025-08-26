FROM python:3.12-slim

# Install uv.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy the application into the container.
COPY . /application

# Install the application dependencies.
WORKDIR /application
RUN uv venv --python 3.12.0
RUN uv sync --frozen --no-cache

# Run the application.
CMD ["/application/.venv/bin/fastapi", "run", "app/main.py", "--port", "8000", "--host", "0.0.0.0"]
