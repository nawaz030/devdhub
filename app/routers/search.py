from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app import crud, schemas

router = APIRouter(tags=['search'])

@router.get("/search", response_model=list[schemas.CommandWithContext])
def search(
    q: str = Query(..., min_length=1, description="Natural-language or keyword search query"),
    service: Optional[str] = Query(None, description="Restrict results to one service slug"),
    limit: int = Query(25, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """
    GET /search?q=remove docker container&service=docker&limit=25
    Params: q (required), service (optional service_slug filter), limit (default 25, max 100)
    DB operation: PostgreSQL full-text search (see Step 14) ranked by ts_rank, descending
    Response: list of commands with service/category context and a relevance `rank`
    Errors: 422 automatically if q is missing/empty (FastAPI validates Query(..., min_length=1))
    """
    rows = crud.search_commands(db, q=q, service_slug=service, limit=limit)
    return [dict(row) for row in rows] 
