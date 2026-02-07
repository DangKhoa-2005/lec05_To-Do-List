from typing import Optional, List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from core.database import get_db
from core.security import get_current_user
from models.user import User
from schemas.todo import (
    TodoCreate,
    TodoUpdate,
    TodoPatch,
    TodoOut,
    TodoListResponse,
)
from services.todo import TodoService

router = APIRouter(prefix="/todos", tags=["Todos"])


# ---------- CRUD ----------
@router.post("", response_model=TodoOut, status_code=201)
def create_todo(
    data: TodoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TodoService(db).create(current_user.id, data)


@router.get("", response_model=TodoListResponse)
def list_todos(
    is_done: Optional[bool] = None,
    q: Optional[str] = None,
    sort: str = Query("created_at", description="Sort field, prefix '-' for descending"),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TodoService(db).list(
        current_user.id, is_done=is_done, q=q, sort=sort, limit=limit, offset=offset
    )


@router.get("/overdue", response_model=List[TodoOut])
def overdue_todos(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TodoService(db).overdue(current_user.id)


@router.get("/today", response_model=List[TodoOut])
def today_todos(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TodoService(db).today(current_user.id)


@router.get("/{todo_id}", response_model=TodoOut)
def get_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TodoService(db).get(todo_id, current_user.id)


@router.put("/{todo_id}", response_model=TodoOut)
def update_todo(
    todo_id: int,
    data: TodoUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TodoService(db).update(todo_id, current_user.id, data)


@router.patch("/{todo_id}", response_model=TodoOut)
def patch_todo(
    todo_id: int,
    data: TodoPatch,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TodoService(db).patch(todo_id, current_user.id, data)


@router.delete("/{todo_id}", status_code=204)
def delete_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    TodoService(db).delete(todo_id, current_user.id)


@router.post("/{todo_id}/complete", response_model=TodoOut)
def complete_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TodoService(db).complete(todo_id, current_user.id)
