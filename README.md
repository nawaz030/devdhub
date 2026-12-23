# DevOps Command Hub

A searchable command reference for Linux, Docker, Git, AWS CLI, and PostgreSQL,
with natural-language full-text search and session-based favorites.

## Quick start

    cp .env.example .env   # edit with a real password
    docker compose up --build
    docker compose exec api python scripts/seed.py

Then open http://localhost:8000

## Run tests

    docker compose exec db psql -U devops_user -d postgres -c "CREATE DATABASE devops_command_hub_test;"
    docker compose exec api pytest -v

## Stack

FastAPI · PostgreSQL (full-text search) · SQLAlchemy · vanilla JS frontend · Docker Compose · GitHub Actions