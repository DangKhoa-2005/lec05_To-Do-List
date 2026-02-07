from datetime import date, datetime
from typing import Optional, List

from pydantic import BaseModel, Field


class TagOut(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    name: str


class TagCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)


class TodoCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = None
    due_date: Optional[date] = None
    tags: Optional[List[str]] = Field(default=None, description="Tag names to attach")


class TodoUpdate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = None
    is_done: bool = False
    due_date: Optional[date] = None
    tags: Optional[List[str]] = None


class TodoPatch(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = None
    is_done: Optional[bool] = None
    due_date: Optional[date] = None
    tags: Optional[List[str]] = None


class TodoOut(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    title: str
    description: Optional[str] = None
    is_done: bool
    due_date: Optional[date] = None
    created_at: datetime
    updated_at: datetime
    owner_id: int
    tags: List[TagOut] = []


class TodoListResponse(BaseModel):
    items: List[TodoOut]
    total: int
    limit: int
    offset: int
