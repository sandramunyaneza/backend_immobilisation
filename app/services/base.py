"""
Service CRUD générique réutilisable par les modules métier.
"""
from typing import Any, Generic, Type, TypeVar

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import Base

ModelT = TypeVar("ModelT", bound=Base)


class CRUDService(Generic[ModelT]):
    def __init__(self, model: Type[ModelT], pk_field: str):
        self.model = model
        self.pk_field = pk_field

    def get(self, db: Session, id_value: int) -> ModelT | None:
        return db.query(self.model).filter(
            getattr(self.model, self.pk_field) == id_value
        ).first()

    def get_or_404(self, db: Session, id_value: int) -> ModelT:
        obj = self.get(db, id_value)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{self.model.__name__} introuvable",
            )
        return obj

    def list_all(self, db: Session, skip: int = 0, limit: int = 100) -> list[ModelT]:
        return db.query(self.model).offset(skip).limit(limit).all()

    def count(self, db: Session) -> int:
        return db.query(self.model).count()

    def create(self, db: Session, data: dict[str, Any]) -> ModelT:
        obj = self.model(**data)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def update(self, db: Session, obj: ModelT, data: dict[str, Any]) -> ModelT:
        for key, value in data.items():
            if value is not None:
                setattr(obj, key, value)
        db.commit()
        db.refresh(obj)
        return obj

    def delete(self, db: Session, obj: ModelT) -> None:
        db.delete(obj)
        db.commit()
