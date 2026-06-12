.PHONY: help up down build test seed lint clean cli

help:
	@echo "╔══════════════════════════════════════════════╗"
	@echo "║   SIG Cloud & DevOps - Makefile             ║"
	@echo "╠══════════════════════════════════════════════╣"
	@echo "║ up         → Démarrer toute la stack        ║"
	@echo "║ down       → Arrêter la stack               ║"
	@echo "║ build      → Construire les images          ║"
	@echo "║ test       → Lancer les tests               ║"
	@echo "║ seed       → Initialiser les données        ║"
	@echo "║ lint       → Linter le code                 ║"
	@echo "║ cli        → Lancer le CLI interactif       ║"
	@echo "║ monitor    → Stack monitoring Prometheus    ║"
	@echo "╚══════════════════════════════════════════════╝"

up:
	docker compose up -d --build
	@echo "Frontend: http://localhost:3000"
	@echo "API:      http://localhost:8000"
	@echo "Docs:     http://localhost:8000/docs"

down:
	docker compose down

build:
	docker compose build

test:
	docker compose run --rm geo-cli geo-cli --help
	@echo "Run backend tests:"
	cd backend && python -m pytest tests/ -v

seed:
	docker compose run --rm geo-cli python /app/seed.py || \
	docker compose exec geo-api python seed.py

lint:
	ruff check backend/ cli/ --ignore=E501,F821

cli:
	docker compose run --rm geo-cli

monitor:
	docker compose -f docker-compose.yml -f docker-compose.monitoring.yml up -d prometheus grafana postgis-exporter
	@echo "Grafana:   http://localhost:3001 (admin/admin)"
	@echo "Prometheus: http://localhost:9090"

logs:
	docker compose logs -f

clean:
	docker compose down -v
	docker system prune -f
