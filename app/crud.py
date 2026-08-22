from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import models, schemas


# ---------- Services ----------

def get_services(db: Session):
    return db.query(models.Service).order_by(models.Service.name).all()


def get_service_by_slug(db: Session, slug: str) -> Optional[models.Service]:
    return db.query(models.Service).filter(models.Service.slug == slug).first()


# ---------- Categories ----------

def get_categories_for_service(db: Session, service_id: int):
    return (
        db.query(models.Category)
        .filter(models.Category.service_id == service_id)
        .order_by(models.Category.name)
        .all()
    )


# ---------- Commands ----------

def get_commands_for_service(db: Session, service_slug: str, category_slug: Optional[str] = None):
    query = (
        db.query(models.Command)
        .join(models.Category, models.Command.category_id == models.Category.id)
        .join(models.Service, models.Category.service_id == models.Service.id)
        .filter(models.Service.slug == service_slug)
    )
    if category_slug:
        query = query.filter(models.Category.slug == category_slug)
    return query.order_by(models.Command.command).all()


def get_command_by_id(db: Session, command_id: int) -> Optional[models.Command]:
    return db.query(models.Command).filter(models.Command.id == command_id).first()


# ---------- Search ----------

def search_commands(db: Session, q: str, service_slug: Optional[str] = None, limit: int = 25):
    """
    Full-text search using PostgreSQL's tsvector/tsquery, ranked by relevance.
    plainto_tsquery safely turns a raw user string (e.g. "remove docker container")
    into a tsquery, handling stopwords and stemming automatically — no manual
    query-string sanitization needed.
    """
    sql = """
        SELECT
            c.id, c.category_id, c.command, c.short_description, c.explanation,
            c.example, c.tags, c.created_at,
            cat.name AS category_name,
            s.name AS service_name,
            s.slug AS service_slug,
            ts_rank(c.search_vector, plainto_tsquery('english', :q)) AS rank
        FROM commands c
        JOIN categories cat ON cat.id = c.category_id
        JOIN services s ON s.id = cat.service_id
        WHERE c.search_vector @@ plainto_tsquery('english', :q)
    """
    params = {"q": q, "limit": limit}
    if service_slug:
        sql += " AND s.slug = :service_slug"
        params["service_slug"] = service_slug

    sql += " ORDER BY rank DESC LIMIT :limit"

    result = db.execute(text(sql), params)
    return result.mappings().all()


# ---------- Favorites ----------

def add_favorite(db: Session, session_id: str, command_id: int) -> models.Favorite:
    existing = (
        db.query(models.Favorite)
        .filter(models.Favorite.session_id == session_id, models.Favorite.command_id == command_id)
        .first()
    )
    if existing:
        return existing  # idempotent: favoriting an already-favorited command is a no-op
    favorite = models.Favorite(session_id=session_id, command_id=command_id)
    db.add(favorite)
    db.commit()
    db.refresh(favorite)
    return favorite


def list_favorites(db: Session, session_id: str):
    return (
        db.query(models.Favorite)
        .filter(models.Favorite.session_id == session_id)
        .order_by(models.Favorite.created_at.desc())
        .all()
    )


def remove_favorite(db: Session, session_id: str, command_id: int) -> bool:
    favorite = (
        db.query(models.Favorite)
        .filter(models.Favorite.session_id == session_id, models.Favorite.command_id == command_id)
        .first()
    )
    if not favorite:
        return False
    db.delete(favorite)
    db.commit()
    return True