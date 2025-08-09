# Makefile for Local RAG Application

# Default command: show help
help:
	@echo "Commands:"
	@echo "  make up        - Start all services in detached mode"
	@echo "  make build     - Build or rebuild services"
	@echo "  make down      - Stop all services"
	@echo "  make logs      - Follow logs from all services"
	@echo "  make test      - Run tests against the backend service"
	@echo "  make clean     - Stop services and remove all data (volumes, networks)"

# Start services in detached mode
up:
	docker-compose up --build -d

# Build or rebuild services
build:
	docker-compose build

# Stop services
down:
	docker-compose down

# Follow logs
logs:
	docker-compose logs -f

# Run tests
test:
	docker-compose exec backend pytest

# Clean up the environment
clean:
	docker-compose down -v --remove-orphans

.PHONY: help up build down logs test clean
