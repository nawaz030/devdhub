from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from ..database import get_db

router = APIRouter(prefix = "/api")
@router.get("/search")
def search_commands(q: str, db: Session = Depends(get_db)):
    sql = text("""
        SELECT id, command, short_desc, explanation, example
        FROM commands
        WHERE search_vector @@ plainto_tsquery('english', :query)
        ORDER BY ts_rank(search_vector, plainto_tsquery('english', :query)) DESC LIMIT 10 """ )
    result = db.execute(sql, {"query": q})
    return [dict(row._mapping) for row in result]    
