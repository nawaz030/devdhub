from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import crud, schemas

router = APIRouter(tags=['commands'])
@router.get("/services",response_model=list[schemas.ServiceOut])
def list_services(db: Session = Depends(get_db)):
    """
    GET /services 
    params: none
    DB operation: SELECT * FROM services ORDER BY name
    Returns : array of services (Linux, Docker, Gits, Aws, CLI, PostgreSQL)
    """
    return crud.get_services(db)

@router.get("/services/{service_slug}/categories", response_model=list[schemas.CategoryOut])
def list_categories(service_slug: str, db: Session = Depends(get_db)):
    """
    GET /services/{service_slug}/categories
    Params: service_slug (path) e.g. "linux"
    DB operation: SELECT service by slug, 404 if missing, then SELECT its categories
    Errors: 404 if service_slug doesn't match any service
    """
    service = crud.get_service_by_slug(db, service_slug)
    if not service:
        raise HTTPException(status_code=404, detail=f"Service '{service_slug}' not found")
    return crud.get_categories_for_service(db, service.id)


@router.get("/services/{service_slug}/commands", response_model=list[schemas.CommandOut])
def list_commands(
    service_slug: str,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """
    GET /services/{service_slug}/commands?category=permissions
    Params: service_slug (path), category (optional query param = category slug)
    DB operation: JOIN commands -> categories -> services, filtered by slug(s)
    Errors: 404 if service_slug doesn't match any service
    """
    service = crud.get_service_by_slug(db, service_slug)
    if not service:
        raise HTTPException(status_code=404, detail=f"Service '{service_slug}' not found")
    return crud.get_commands_for_service(db, service_slug, category)


@router.get("/commands/{command_id}", response_model=schemas.CommandOut)
def get_command(command_id: int, db: Session = Depends(get_db)):
    """
    GET /commands/{command_id}
    Params: command_id (path)
    DB operation: SELECT * FROM commands WHERE id = :id
    Errors: 404 if not found
    """
    command = crud.get_command_by_id(db, command_id)
    if not command:
        raise HTTPException(status_code=404, detail="Command not found")
    return command