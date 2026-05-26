.PHONY: start stop logs migrate test seed build clean

start:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d

stop:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml down

logs:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml logs -f

migrate:
	docker compose exec coordinator alembic upgrade head

test:
	docker compose exec coordinator python -m pytest tests/ -v

seed:
	docker compose exec coordinator python /app/scripts/seed_admin.py

build:
	docker compose -f docker-compose.yml build

clean:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml down -v --remove-orphans
	docker system prune -f
