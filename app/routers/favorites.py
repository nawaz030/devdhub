from fastapi import APIRouter, Depends , HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import crud, schemas
router = APIRouter(prefix="/favorites",tags=["Favorites"])

@router.post("", response_model=schemas.FavoriteOut, status_code=201)
def create_favorite(payload: schemas.FavoriteCreate, db: Session = Depends(get_db)):
    """
    POST /favorites
    Body: { "session_id": "uuid-from-localstorage", "command_id": 42 }
    DB operation: INSERT INTO favorites (idempotent — see crud.add_favorite)
    Response: 201 with the created (or existing) favorite row
    Errors: 404 if command_id doesn't reference a real command (FK would otherwise raise IntegrityError)
    """
    command = crud.get_command_by_id(db, payload.command_id)
    if not command:
        raise HTTPException(status_code=404, detail="Command not found")
    return crud.add_favorite(db, payload.session_id, payload.command_id)


@router.get("/{session_id}", response_model=list[schemas.FavoriteWithCommand])
def get_favorites(session_id: str, db: Session = Depends(get_db)):
    """
    GET /favorites/{session_id}
    Params: session_id (path) — the browser's localStorage UUID
    DB operation: SELECT favorites WHERE session_id = :id, joined to their commands
    Response: list of favorites, each including the full command it points to
    """
    return crud.list_favorites(db, session_id)


@router.delete("/{session_id}/{command_id}", status_code=204)
def delete_favorite(session_id: str, command_id: int, db: Session = Depends(get_db)):
    """
    DELETE /favorites/{session_id}/{command_id}
    Params: session_id, command_id (both path)
    DB operation: DELETE FROM favorites WHERE session_id = :sid AND command_id = :cid
    Response: 204 No Content on success
    Errors: 404 if that session never favorited that command
    """
    removed = crud.remove_favorite(db, session_id, command_id)
    if not removed:
        raise HTTPException(status_code=404, detail="Favorite not found")
