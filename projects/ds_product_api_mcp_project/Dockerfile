# DS Product API MCP Server Dockerfile
# Multi-stage build for production optimization

# Build stage
FROM python:3.11-slim as builder

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Create and activate virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy requirements and install Python dependencies
COPY pyproject.toml ./
RUN pip install --upgrade pip && \
    pip install -e .[prod,monitoring]

# Production stage
FROM python:3.11-slim as production

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/opt/venv/bin:$PATH" \
    DS_PRODUCT_API_MCP_HOST=0.0.0.0 \
    DS_PRODUCT_API_MCP_PORT=8000 \
    DS_PRODUCT_API_MCP_WORKERS=4 \
    DS_PRODUCT_API_MCP_LOG_LEVEL=info

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy virtual environment from builder stage
COPY --from=builder /opt/venv /opt/venv

# Create non-root user
RUN groupadd -r dsproductapi && useradd -r -g dsproductapi dsproductapi

# Create application directory
WORKDIR /app

# Copy application code
COPY bases/ ./bases/
COPY components/ ./components/
COPY projects/ds_product_api_mcp_project/ ./projects/ds_product_api_mcp_project/

# Set ownership
RUN chown -R dsproductapi:dsproductapi /app

# Switch to non-root user
USER dsproductapi

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Expose port
EXPOSE 8000

# Default command
CMD ["python", "-m", "bases.mcp.ds_product_api.core"]
