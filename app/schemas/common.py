"""Schémas Pydantic communs."""
from datetime import date, datetime
from decimal import Decimal
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class MessageResponse(BaseModel):
    message: str


class PaginatedResponse(BaseModel, Generic[T]):
    total: int
    items: list[T]


class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)
