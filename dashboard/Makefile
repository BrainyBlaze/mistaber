# dashboard/Makefile
.PHONY: all test test-backend test-frontend test-e2e dev build clean install typecheck docker-up docker-down

# Default target - run all tests
all: test

# Run all tests
test: test-backend test-frontend
	@echo "All tests passed!"

# Backend tests with coverage
test-backend:
	@echo "Running backend tests..."
	cd backend && python3 -m pytest tests/ -v --tb=short

# Frontend tests with coverage
test-frontend:
	@echo "Running frontend tests..."
	cd frontend && npm test -- --run

# E2E tests (requires running backend)
test-e2e:
	@echo "Running E2E tests..."
	cd frontend && npm run test:e2e

# Development servers
dev:
	@echo "Starting development servers..."
	@echo "Backend: http://localhost:8001"
	@echo "Frontend: http://localhost:5173"
	(cd backend && uvicorn app.main:app --reload --port 8001) & \
	(cd frontend && npm run dev) & \
	wait

# Build frontend for production
build:
	cd frontend && npm run build

# Clean build artifacts
clean:
	rm -rf frontend/dist
	rm -rf backend/.pytest_cache
	find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true

# Install all dependencies
install:
	cd backend && pip install -r requirements.txt
	cd frontend && npm install

# TypeScript type checking
typecheck:
	cd frontend && npm run typecheck

# Docker targets (run from repo root)
docker-up:
	cd .. && docker compose up --build -d

docker-down:
	cd .. && docker compose down
