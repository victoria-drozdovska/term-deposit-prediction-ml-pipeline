# Multi-stage build for efficiency
FROM python:3.12-slim AS builder

WORKDIR /app

# Create a virtual environment and install Python dependencies into it.
# Using Python 3.12 avoids common slim-image build failures on 3.13
# (e.g., NumPy compiling from source when wheels aren't available).
ENV VENV_PATH=/opt/venv
RUN python -m venv "$VENV_PATH" \
    && "$VENV_PATH/bin/pip" install --no-cache-dir --upgrade pip setuptools wheel

# Install API/runtime dependencies only (smaller, faster Cloud Build)
COPY requirements.api.txt .
RUN "$VENV_PATH/bin/pip" install --no-cache-dir -r requirements.api.txt

# Final stage
FROM python:3.12-slim

WORKDIR /app

# Runtime OS dependencies
# - curl: used by container HEALTHCHECK and common smoke tests
# - libgomp1: required by LightGBM/OpenMP at runtime
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy virtual environment from builder
ENV VENV_PATH=/opt/venv
COPY --from=builder "$VENV_PATH" "$VENV_PATH"
ENV PATH="$VENV_PATH/bin:$PATH"

# Run as non-root
RUN useradd -m -u 1000 appuser
USER appuser

# Copy application code
COPY . .

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD sh -c 'curl -f "http://localhost:${PORT:-8000}/health" || exit 1'

# Expose port
EXPOSE 8000

# Run application
CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}"]
