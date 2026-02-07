from typing import Optional, List

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.todo import Todo
from repositories.todo import TodoRepository
from schemas.todo import TodoCreate, TodoUpdate, TodoPatch, TodoOut, TodoListResponse


class TodoService:
    def __init__(self, db: Session):
        self.repo = TodoRepository(db)

    def create(self, owner_id: int, data: TodoCreate) -> TodoOut:
        todo = self.repo.create(
            owner_id=owner_id, title=data.title,
            description=data.description, due_date=data.due_date,
            tags=data.tags,
        )
        return TodoOut.model_validate(todo)

    def get(self, todo_id: int, owner_id: int) -> TodoOut:
        todo = self._get_or_404(todo_id, owner_id)
        return TodoOut.model_validate(todo)

    def list(self, owner_id: int, *, is_done=None, q=None,
             sort="created_at", limit=10, offset=0) -> TodoListResponse:
        items, total = self.repo.list_todos(
            owner_id, is_done=is_done, q=q, sort=sort, limit=limit, offset=offset)
        return TodoListResponse(
            items=[TodoOut.model_validate(t) for t in items],
            total=total, limit=limit, offset=offset)

    def update(self, todo_id: int, owner_id: int, data: TodoUpdate) -> TodoOut:
        todo = self._get_or_404(todo_id, owner_id)
        updated = self.repo.update(
            todo, title=data.title, description=data.description,
            is_done=data.is_done, due_date=data.due_date, tags=data.tags)
        return TodoOut.model_validate(updated)

    def patch(self, todo_id: int, owner_id: int, data: TodoPatch) -> TodoOut:
        todo = self._get_or_404(todo_id, owner_id)
        update_data = data.model_dump(exclude_unset=True)
        updated = self.repo.update(todo, **update_data)
        return TodoOut.model_validate(updated)

    def delete(self, todo_id: int, owner_id: int) -> None:
        todo = self._get_or_404(todo_id, owner_id)
        self.repo.soft_delete(todo)

    def complete(self, todo_id: int, owner_id: int) -> TodoOut:
        todo = self._get_or_404(todo_id, owner_id)
        completed = self.repo.mark_complete(todo)
        return TodoOut.model_validate(completed)

    def overdue(self, owner_id: int) -> List[TodoOut]:
        todos = self.repo.overdue(owner_id)
        return [TodoOut.model_validate(t) for t in todos]

    def today(self, owner_id: int) -> List[TodoOut]:
        todos = self.repo.today(owner_id)
        return [TodoOut.model_validate(t) for t in todos]

    def _get_or_404(self, todo_id: int, owner_id: int) -> Todo:
        todo = self.repo.get_by_id(todo_id, owner_id)
        if not todo:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
        return todo
