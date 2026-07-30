.DEFAULT_GOAL := help

.PHONY: help env build up down down-v restart logs ps health simulate test frontend-dev frontend-build clean

help:
	@echo "make env             copy .env.example to .env (if missing)"
	@echo "make build           build all Docker images"
	@echo "make up              build and start the full stack (detached)"
	@echo "make down            stop the stack"
	@echo "make down-v          stop the stack and remove Postgres/Kafka volumes"
	@echo "make restart         recreate all containers"
	@echo "make logs            tail logs of all services"
	@echo "make ps              show container status"
	@echo "make health          curl /health on every backend service"
	@echo "make simulate        run scripts/simulate_email.sh against the running stack"
	@echo "make test            run the rules-engine pytest suite"
	@echo "make frontend-dev    run the Next.js dev server locally (outside Docker)"
	@echo "make frontend-build  build the Next.js frontend locally (outside Docker)"
	@echo "make clean           remove Python/Next.js build caches"

env:
	@test -f .env || cp .env.example .env

build: env
	docker compose build

up: env
	docker compose up -d --build

down:
	docker compose down

down-v:
	docker compose down -v

restart: down up

logs:
	docker compose logs -f

ps:
	docker compose ps

health:
	@for port in 8000 8001 8002 8003 8004 8005 8006 8007; do \
		printf "%s: " "$$port"; \
		curl -s -o /dev/null -w "%{http_code}\n" http://localhost:$$port/health || echo "unreachable"; \
	done

simulate:
	./scripts/simulate_email.sh

test:
	@test -d backend/services/rules-engine/.venv || python3 -m venv backend/services/rules-engine/.venv
	backend/services/rules-engine/.venv/bin/pip install -q -r backend/services/rules-engine/requirements-dev.txt
	backend/services/rules-engine/.venv/bin/python -m pytest backend/services/rules-engine/tests -q

frontend-dev:
	cd frontend && npm install && npm run dev

frontend-build:
	cd frontend && npm install && npm run build

clean:
	find backend -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find backend -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf frontend/.next
