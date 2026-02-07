from datetime import datetime, timezone
from typing import Optional, List, Tuple

from sqlalchemy.orm import Session, joinedload

from models.todo import Todo


class TodoRepository:
    def __init__(self, db: Session):
        self.db = db

    def _base_query(self, owner_id: int):
        return self.db.query(Todo).filter(Todo.owner_id == owner_id)

    def create(self, owner_id: int, **kwargs) -> Todo:
        todo = Todo(owner_id=owner_id, **kwargs)
        self.db.add(todo)
        self.db.commit()
        self.db.refresh(todo)
        return todo

    def get_by_id(self, todo_id: int, owner_id: int) -> Todo | None:
        return self._base_query(owner_id).filter(Todo.id == todo_id).first()

    def list_todos(
        self, owner_id: int, *, is_done: Optional[bool] = None,
        q: Optional[str] = None, sort: str = "created_at",
        limit: int = 10, offset: int = 0,
    ) -> Tuple[List[Todo], int]:
        query = self._base_query(owner_id)
        if is_done is not None:
            query = query.filter(Todo.is_done == is_done)
        if q:
            query = query.filter(Todo.title.ilike(f"%{q}%"))
        total = query.count()
        descending = sort.startswith("-")
        col_name = sort.lstrip("-")
        col = getattr(Todo, col_name, Todo.created_at)
        query = query.order_by(col.desc() if descending else col.asc())
        items = query.offset(offset).limit(limit).all()
        return items, total

    def update(self, todo: Todo, **kwargs) -> Todo:
        for key, value in kwargs.items():
            if value is not None:
                setattr(todo, key, value)
        todo.updated_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(todo)
        return todo

    def soft_delete(self, todo: Todo) -> None:
        self.db.delete(todo)
        self.db.commit()

    def mark_complete(self, todo: Todo) -> Todo:
        todo.is_done = True
        todo.updated_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(todo)
        return todo
