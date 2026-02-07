"""Todos router — Cap 4 (no auth required yet)."""
from typing import Optional, List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from core.database import get_db
from schemas.todo import (
    TodoCreate, TodoUpdate, TodoPatch, TodoOut, TodoListResponse,
)
from services.todo import TodoService

router = APIRouter(prefix="/todos", tags=["Todos"])


@router.post("", response_model=TodoOut, status_code=201)
def create_todo(data: TodoCreate, db: Session = Depends(get_db)):
    return TodoService(db).create(owner_id=1, data=data)


@router.get("", response_model=TodoListResponse)
def list_todos(
    is_done: Optional[bool] = None,
    q: Optional[str] = None,
    sort: str = Query("created_at"),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    return TodoService(db).list(owner_id=1, is_done=is_done, q=q, sort=sort, limit=limit, offset=offset)


@router.get("/{todo_id}", response_model=TodoOut)
def get_todo(todo_id: int, db: Session = Depends(get_db)):
    return TodoService(db).get(todo_id, owner_id=1)


@router.put("/{todo_id}", response_model=TodoOut)
def update_todo(todo_id: int, data: TodoUpdate, db: Session = Depends(get_db)):
    return TodoService(db).update(todo_id, owner_id=1, data=data)


@router.patch("/{todo_id}", response_model=TodoOut)
def patch_todo(todo_id: int, data: TodoPatch, db: Session = Depends(get_db)):
    return TodoService(db).patch(todo_id, owner_id=1, data=data)


@router.delete("/{todo_id}", status_code=204)
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    TodoService(db).delete(todo_id, owner_id=1)


@router.post("/{todo_id}/complete", response_model=TodoOut)
def complete_todo(todo_id: int, db: Session = Depends(get_db)):
    return TodoService(db).complete(todo_id, owner_id=1)
