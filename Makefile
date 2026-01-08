# UEM Linux Endpoint Test Lab - Makefile

.PHONY: help setup start stop restart logs clean test test-api test-ssh install-deps

# Default target
help:
	@echo "UEM Linux Endpoint Test Lab - Available Commands"
	@echo "================================================="
	@echo "  make setup         - Setup the test lab (install dependencies)"
	@echo "  make start         - Start all services (Docker)"
	@echo "  make stop          - Stop all services"
	@echo "  make restart       - Restart all services"
	@echo "  make logs          - View logs from all services"
	@echo "  make logs-server   - View UEM server logs"
	@echo "  make logs-endpoint - View endpoint logs"
	@echo "  make clean         - Clean up containers and volumes"
	@echo "  make test          - Run all tests"
	@echo "  make test-api      - Run API tests only"
	@echo "  make test-ssh      - Run SSH endpoint tests"
	@echo "  make install-deps  - Install Python dependencies"
	@echo "  make status        - Check server status"
	@echo "  make shell-server  - Open shell in server container"
	@echo "  make shell-endpoint- Open shell in endpoint-1 container"

# Setup the test lab
setup: install-deps
	@echo "Setting up UEM Test Lab..."
	@docker-compose build

# Install Python dependencies
install-deps:
	@echo "Installing Python dependencies..."
	@pip install -r requirements.txt

# Start all services
start:
	@echo "Starting UEM Test Lab..."
	@docker-compose up -d
	@echo "Waiting for services to start..."
	@sleep 5
	@echo "Services started!"
	@echo "Server UI: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"

# Stop all services
stop:
	@echo "Stopping UEM Test Lab..."
	@docker-compose down

# Restart all services
restart: stop start

# View logs from all services
logs:
	@docker-compose logs -f

# View server logs
logs-server:
	@docker-compose logs -f uem-server

# View endpoint logs
logs-endpoint:
	@docker-compose logs -f endpoint-1 endpoint-2 endpoint-3

# Clean up
clean:
	@echo "Cleaning up UEM Test Lab..."
	@docker-compose down -v
	@rm -f server/*.db
	@rm -f test_*.db
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@echo "Cleanup complete!"

# Run all tests
test:
	@echo "Running all tests..."
	@pytest tests/ -v

# Run API tests only
test-api:
	@echo "Running API tests..."
	@pytest tests/api/ -v

# Run SSH endpoint tests
test-ssh:
	@echo "Running SSH endpoint tests..."
	@pytest tests/endpoint/ -v --run-ssh-tests

# Check server status
status:
	@curl -s http://localhost:8000/status | python3 -m json.tool

# Open shell in server container
shell-server:
	@docker-compose exec uem-server /bin/bash

# Open shell in endpoint container
shell-endpoint:
	@docker-compose exec endpoint-1 /bin/bash

# Build containers
build:
	@docker-compose build

# View running containers
ps:
	@docker-compose ps
