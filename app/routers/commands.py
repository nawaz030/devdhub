from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix='/api')
@router.get("/services",response_model=list[schemas.ServiceOut])
def list_services(db: Session = Depends(get_db)):
    return db.query(models.Service).all()


@router.get("/services/{service_name}/commands",
response_model=list[schemas.CommandOut])
def get_commands(service_name: str, db: Session = Depends(get_db)):
    return (
        db.query(models.Command)
        .join(models.Category)
        .join(models.Service)
        .filter(models.Service.name == service_name)
        .all()
    )