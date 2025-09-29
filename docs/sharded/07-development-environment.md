# MCP Platform - Development Environment & Setup

**Version**: 1.0  
**Date**: December 2024  
**Status**: Development Phase  
**Focus**: Developer Setup & Environment Configuration  

---

## 🛠️ Development Environment Overview

The MCP Platform development environment is designed for maximum productivity and consistency across the development team. It leverages modern Python tooling, containerization, and Polylith architecture to provide a seamless development experience.

### Key Principles

- **Consistency**: Identical development environment across all team members
- **Simplicity**: Quick setup and easy onboarding for new developers
- **Performance**: Fast builds, tests, and development cycles
- **Isolation**: Clean separation between development and production environments
- **Reproducibility**: Deterministic builds and deployments

---

## 📋 Prerequisites

### System Requirements

**Operating System**:
- macOS 10.15+ (Darwin)
- Linux (Ubuntu 20.04+ or equivalent)
- Windows 10+ with WSL2

**Hardware Requirements**:
- **CPU**: 4+ cores recommended
- **RAM**: 8GB+ recommended (16GB+ for full development)
- **Storage**: 10GB+ free space
- **Network**: Stable internet connection for package downloads

### Required Software

**Python Environment**:
- **Python**: 3.12+ (managed by UV)
- **UV**: Latest version (Python package manager)
- **Git**: 2.30+ for version control

**Containerization**:
- **Docker**: 20.10+ with Docker Compose
- **Kubernetes**: 1.25+ (for production testing)

**Development Tools**:
- **IDE**: VS Code, PyCharm, or equivalent
- **Terminal**: Modern terminal with shell support
- **Browser**: Chrome, Firefox, or Safari for testing

---

## 🚀 Quick Start Guide

### 1. Clone Repository

```bash
# Clone the repository
git clone https://github.com/your-org/mcp-platform.git
cd mcp-platform

# Verify Python version
python --version  # Should be 3.12+
```

### 2. Install UV Package Manager

```bash
# Install UV (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Verify installation
uv --version
```

### 3. Install Dependencies

```bash
# Install all dependencies
uv sync

# Verify installation
uv run python --version
```

### 4. Run Development Environment

```bash
# Start development environment
uv run development/tung.py

# Or run specific services
uv run python -m bases.mcp.consumer
uv run python -m bases.mcp.message_api
uv run python -m bases.mcp.greet_api
```

### 5. Run Tests

```bash
# Run all tests
uv run pytest

# Run specific test categories
uv run pytest test/components/
uv run pytest test/bases/

# Run with coverage
uv run pytest --cov=components --cov=bases
```

### 6. Type Checking

```bash
# Run type checking
uv run mypy

# Run type checking on specific modules
uv run mypy components/
uv run mypy bases/
```

---

## 🏗️ Project Structure

### Monorepo Organization

```
mcp-platform/
├── components/              # Reusable business logic
│   └── mcp/
│       ├── database/        # Database components
│       ├── kafka/          # Kafka components
│       ├── schema/         # Schema components
│       └── log/            # Logging components
├── bases/                  # MCP server entry points
│   └── mcp/
│       ├── consumer/       # Consumer service
│       ├── message_api/    # Message API service
│       └── greet_api/      # Greeting service
├── projects/               # Deployment configurations
│   ├── consumer_project/
│   ├── message_fastapi_project/
│   └── my_aws_lambda_project/
├── development/            # Development tools
│   ├── kafka/             # Kafka development setup
│   └── tung.py            # Development runner
├── test/                  # Test files
│   ├── components/
│   └── bases/
├── docs/                  # Documentation
│   └── sharded/          # Sharded documentation
└── pyproject.toml         # Project configuration
```

### Polylith Structure

**Components** (`components/mcp/`):
- Pure business logic with no framework dependencies
- Reusable across multiple MCP servers
- Independently testable
- Framework-agnostic

**Bases** (`bases/mcp/`):
- MCP server entry points
- Framework-specific implementations
- Deployment configurations
- API endpoints and routing

**Projects** (`projects/`):
- Deployment-specific configurations
- Environment-specific settings
- Build and deployment scripts
- Service-specific dependencies

---

## 🔧 Development Tools

### UV Package Manager

**Configuration** (`pyproject.toml`):
```toml
[project]
name = "mcp-platform"
version = "0.1.0"
description = "AI-Driven Dropshipping Platform with FastMCP 2.x"
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn>=0.24.0",
    "sqlalchemy>=2.0.0",
    "kafka-python>=2.0.0",
    "pydantic>=2.0.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.uv]
dev-dependencies = [
    "pytest>=7.0.0",
    "pytest-cov>=4.0.0",
    "mypy>=1.0.0",
    "black>=23.0.0",
    "isort>=5.0.0",
    "flake8>=6.0.0",
]
```

**Common Commands**:
```bash
# Install dependencies
uv sync

# Add new dependency
uv add package-name

# Add development dependency
uv add --dev package-name

# Run commands
uv run python script.py
uv run pytest
uv run mypy
```

### Type Checking (MyPy)

**Configuration** (`mypy.ini`):
```ini
[mypy]
python_version = 3.12
warn_return_any = True
warn_unused_configs = True
disallow_untyped_defs = True
disallow_incomplete_defs = True
check_untyped_defs = True
disallow_untyped_decorators = True
no_implicit_optional = True
warn_redundant_casts = True
warn_unused_ignores = True
warn_no_return = True
warn_unreachable = True
strict_equality = True
```

**Usage**:
```bash
# Run type checking
uv run mypy

# Run on specific modules
uv run mypy components/
uv run mypy bases/

# Generate type stubs
uv run mypy --generate-stub components/
```

### Code Formatting

**Black Configuration**:
```bash
# Format code
uv run black .

# Check formatting
uv run black --check .

# Format specific files
uv run black components/ bases/
```

**isort Configuration**:
```bash
# Sort imports
uv run isort .

# Check import sorting
uv run isort --check-only .

# Sort specific files
uv run isort components/ bases/
```

### Linting

**Flake8 Configuration**:
```bash
# Run linting
uv run flake8 .

# Run on specific modules
uv run flake8 components/ bases/

# Run with specific rules
uv run flake8 --select E,W components/
```

---

## 🐳 Container Development

### Docker Development

**Docker Compose** (`development/kafka/docker-compose.yml`):
```yaml
version: '3.8'
services:
  zookeeper:
    image: confluentinc/cp-zookeeper:latest
    environment:
      ZOOKEEPER_CLIENT_PORT: 2181
      ZOOKEEPER_TICK_TIME: 2000

  kafka:
    image: confluentinc/cp-kafka:latest
    depends_on:
      - zookeeper
    ports:
      - "9092:9092"
    environment:
      KAFKA_BROKER_ID: 1
      KAFKA_ZOOKEEPER_CONNECT: zookeeper:2181
      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://localhost:9092
      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 1

  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: mcp_platform
      POSTGRES_USER: mcp_user
      POSTGRES_PASSWORD: mcp_password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

**Usage**:
```bash
# Start development services
cd development/kafka
docker-compose up -d

# Stop development services
docker-compose down

# View logs
docker-compose logs -f
```

### Development Runner

**Tung Development Script** (`development/tung.py`):
```python
#!/usr/bin/env python3
"""
Development runner for MCP Platform
"""

import subprocess
import sys
from pathlib import Path

def run_development():
    """Run the development environment"""
    print("🚀 Starting MCP Platform Development Environment")
    
    # Start Kafka and PostgreSQL
    print("📦 Starting development services...")
    subprocess.run(["docker-compose", "up", "-d"], cwd="development/kafka")
    
    # Run MCP servers
    print("🔧 Starting MCP servers...")
    servers = [
        "bases.mcp.consumer",
        "bases.mcp.message_api", 
        "bases.mcp.greet_api"
    ]
    
    for server in servers:
        print(f"Starting {server}...")
        subprocess.Popen([sys.executable, "-m", server])

if __name__ == "__main__":
    run_development()
```

---

## 🧪 Testing Framework

### Test Structure

```
test/
├── components/             # Component tests
│   └── mcp/
│       ├── database/
│       ├── kafka/
│       └── schema/
├── bases/                  # Base tests
│   └── mcp/
│       ├── consumer/
│       └── message_api/
└── conftest.py            # Test configuration
```

### Test Configuration

**pytest Configuration**:
```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=components --cov=bases

# Run specific test file
uv run pytest test/components/mcp/database/test_core.py

# Run with verbose output
uv run pytest -v

# Run with parallel execution
uv run pytest -n auto
```

### Test Categories

**Unit Tests**:
- Test individual components in isolation
- Mock external dependencies
- Fast execution (< 1 second per test)

**Integration Tests**:
- Test component interactions
- Use real databases and services
- Moderate execution time (< 10 seconds per test)

**End-to-End Tests**:
- Test complete workflows
- Use production-like environment
- Longer execution time (< 60 seconds per test)

---

## 🔍 Debugging & Troubleshooting

### Common Issues

**Python Version Issues**:
```bash
# Check Python version
python --version

# Install correct Python version
uv python install 3.12
```

**Dependency Issues**:
```bash
# Clean and reinstall dependencies
rm -rf .venv
uv sync

# Update dependencies
uv sync --upgrade
```

**Database Connection Issues**:
```bash
# Check database status
docker-compose ps

# Restart database
docker-compose restart postgres

# Check database logs
docker-compose logs postgres
```

**Kafka Connection Issues**:
```bash
# Check Kafka status
docker-compose ps

# Restart Kafka
docker-compose restart kafka

# Check Kafka logs
docker-compose logs kafka
```

### Debug Tools

**VS Code Configuration** (`.vscode/launch.json`):
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: Current File",
            "type": "python",
            "request": "launch",
            "program": "${file}",
            "console": "integratedTerminal",
            "cwd": "${workspaceFolder}"
        },
        {
            "name": "Python: MCP Consumer",
            "type": "python",
            "request": "launch",
            "module": "bases.mcp.consumer",
            "console": "integratedTerminal",
            "cwd": "${workspaceFolder}"
        }
    ]
}
```

**Logging Configuration**:
```python
import logging
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('development.log')
    ]
)
```

---

## 📚 Development Resources

### Documentation

- **Architecture**: `docs/sharded/03-technical-architecture.md`
- **API Reference**: Auto-generated from code
- **Component Guide**: `docs/sharded/04-business-capabilities.md`
- **Deployment Guide**: `docs/sharded/10-deployment-infrastructure.md`

### Useful Commands

```bash
# Development workflow
uv sync                    # Install dependencies
uv run pytest            # Run tests
uv run mypy              # Type checking
uv run black .           # Format code
uv run isort .           # Sort imports
uv run flake8 .          # Lint code

# Service management
docker-compose up -d     # Start services
docker-compose down      # Stop services
docker-compose logs -f   # View logs

# MCP server development
uv run python -m bases.mcp.consumer      # Run consumer
uv run python -m bases.mcp.message_api   # Run message API
uv run python -m bases.mcp.greet_api     # Run greeting API
```

### IDE Setup

**VS Code Extensions**:
- Python
- Pylance
- Black Formatter
- isort
- Flake8
- Docker
- Kubernetes

**PyCharm Configuration**:
- Python Interpreter: Use UV virtual environment
- Code Style: Black formatter
- Inspections: Enable MyPy type checking
- Run Configuration: Set working directory to project root

---

*This document provides comprehensive guidance for setting up and using the MCP Platform development environment effectively.*
