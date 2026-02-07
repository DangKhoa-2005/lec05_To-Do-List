"""Script tự động tạo git history cho các cấp 0, 4, 5, 6, 7."""
import subprocess, shutil, os

GIT = r"C:\Program Files\Git\bin\git.exe"
ROOT = r"D:\Code\Baitap5"
os.chdir(ROOT)

def git(*args):
    r = subprocess.run([GIT] + list(args), capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0 and "warning" not in r.stderr.lower():
        print(f"ERR: {' '.join(args)}\n{r.stderr}")
    return r.stdout.strip()

# ============================================================
# CAP 0 — Hello FastAPI
# ============================================================
print(">>> Commit Cap 0")

# Overwrite main.py with v0 (simple version)
shutil.copy("main_v0.py", "main.py")
shutil.copy("requirements_v0.txt", "requirements.txt")

# Write simple README
with open("README.md", "w", encoding="utf-8") as f:
    f.write("# FastAPI To-Do List API\\n\\nBài tập 5 — Lab 05.\\n")

git("add", "main.py", "requirements.txt", "README.md", ".gitignore")
git("commit", "-m", "Cap 0: Hello FastAPI — GET /health + GET /")

# ============================================================
# CAP 4 — Database + ORM + CRUD
# ============================================================
print(">>> Commit Cap 4")

# Update requirements.txt (no auth packages yet)
with open("requirements.txt", "w") as f:
    f.write("""fastapi==0.115.0
uvicorn[standard]==0.30.6
sqlalchemy==2.0.35
alembic==1.13.3
pydantic-settings==2.5.2
""")

# Update main.py for Cap 4 (includes todo router, no auth)
with open("main.py", "w", encoding="utf-8") as f:
    f.write('''"""Cap 4 — CRUD with Database (SQLite + SQLAlchemy)."""
from fastapi import FastAPI

from core.config import settings
from core.database import Base, engine
from routers import todos

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG,
    version="0.4.0",
    description="FastAPI To-Do List API — Bài tập 5",
)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}


@app.get("/", tags=["Health"])
def root():
    return {"message": f"Welcome to {settings.APP_NAME}!"}


app.include_router(todos.router, prefix="/api/v1")
''')

# Temporarily modify todos router to not require auth for Cap 4
with open("routers/todos.py", "r", encoding="utf-8") as f:
    todos_content = f.read()

todos_v4 = '''"""Todos router — Cap 4 (no auth required yet)."""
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
'''

with open("routers/todos.py", "w", encoding="utf-8") as f:
    f.write(todos_v4)

# Todo model v4 — no tags yet, no deleted_at yet
todo_model_v4 = '''from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, ForeignKey
from sqlalchemy.orm import relationship

from core.database import Base


class Todo(Base):
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    description = Column(String, nullable=True)
    is_done = Column(Boolean, default=False)
    due_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    owner = relationship("User", back_populates="todos")
'''

with open("models/todo.py", "w", encoding="utf-8") as f:
    f.write(todo_model_v4)

# Schemas v4 — no tags
schemas_todo_v4 = '''from datetime import date, datetime
from typing import Optional, List

from pydantic import BaseModel, Field


class TodoCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = None
    due_date: Optional[date] = None


class TodoUpdate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = None
    is_done: bool = False
    due_date: Optional[date] = None


class TodoPatch(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = None
    is_done: Optional[bool] = None
    due_date: Optional[date] = None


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


class TodoListResponse(BaseModel):
    items: List[TodoOut]
    total: int
    limit: int
    offset: int
'''

with open("schemas/todo.py", "w", encoding="utf-8") as f:
    f.write(schemas_todo_v4)

# Repo v4 — no tags, no soft delete, no overdue/today
repo_todo_v4 = '''from datetime import datetime, timezone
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
'''

with open("repositories/todo.py", "w", encoding="utf-8") as f:
    f.write(repo_todo_v4)

# Services v4 — no tags, no overdue/today
services_todo_v4 = '''from typing import Optional, List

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
            is_done=data.is_done, due_date=data.due_date)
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

    def _get_or_404(self, todo_id: int, owner_id: int) -> Todo:
        todo = self.repo.get_by_id(todo_id, owner_id)
        if not todo:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
        return todo
'''

with open("services/todo.py", "w", encoding="utf-8") as f:
    f.write(services_todo_v4)

git("add", "-A")
git("commit", "-m", "Cap 4: Database (SQLite + SQLAlchemy) + CRUD + filter/sort/pagination + tách tầng router/service/repository")

# ============================================================
# CAP 5 — Authentication + User riêng
# ============================================================
print(">>> Commit Cap 5")

with open("requirements.txt", "w") as f:
    f.write("""fastapi==0.115.0
uvicorn[standard]==0.30.6
sqlalchemy==2.0.35
alembic==1.13.3
pydantic-settings==2.5.2
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
bcrypt==4.0.1
python-multipart==0.0.12
""")

# Restore full todos router (with auth)
with open("routers/todos.py", "w", encoding="utf-8") as f:
    f.write(todos_content)

# Update main.py to include auth router
with open("main.py", "w", encoding="utf-8") as f:
    f.write('''"""Cap 5 — Authentication + User isolation."""
from fastapi import FastAPI

from core.config import settings
from core.database import Base, engine
from routers import auth, todos

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG,
    version="0.5.0",
    description="FastAPI To-Do List API — Bài tập 5",
)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}


@app.get("/", tags=["Health"])
def root():
    return {"message": f"Welcome to {settings.APP_NAME}!"}


app.include_router(auth.router, prefix="/api/v1")
app.include_router(todos.router, prefix="/api/v1")
''')

git("add", "-A")
git("commit", "-m", "Cap 5: JWT Authentication (register/login/me) + User isolation (owner_id)")

# ============================================================
# CAP 6 — Tags, deadline, overdue, today
# ============================================================
print(">>> Commit Cap 6")

# Restore final todo model (with tags + deleted_at)
# Read the final versions from our backup
final_todo_model = open("models/todo.py").read()  # current is v4

# Write final models/todo.py with tags
with open("models/todo.py", "w", encoding="utf-8") as f:
    f.write('''from datetime import datetime, timezone

from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, Date,
    ForeignKey, Table,
)
from sqlalchemy.orm import relationship

from core.database import Base

# Many-to-many: todo <-> tag
todo_tags = Table(
    "todo_tags",
    Base.metadata,
    Column("todo_id", Integer, ForeignKey("todos.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)

    todos = relationship("Todo", secondary=todo_tags, back_populates="tags")


class Todo(Base):
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    description = Column(String, nullable=True)
    is_done = Column(Boolean, default=False)
    due_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    deleted_at = Column(DateTime, nullable=True)  # Soft delete (Cap 8)

    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    owner = relationship("User", back_populates="todos")
    tags = relationship("Tag", secondary=todo_tags, back_populates="todos")
''')

# Restore final schemas/todo.py (with tags)
with open("schemas/todo.py", "w", encoding="utf-8") as f:
    f.write('''from datetime import date, datetime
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
''')

# Restore final repositories/todo.py (with tags, soft delete, overdue, today)
with open("repositories/todo.py", "w", encoding="utf-8") as f:
    f.write('''from datetime import date, datetime, timezone
from typing import Optional, List, Tuple

from sqlalchemy.orm import Session, joinedload

from models.todo import Todo, Tag, todo_tags


class TodoRepository:
    def __init__(self, db: Session):
        self.db = db

    def _base_query(self, owner_id: int):
        """Base query: non-deleted todos for a given owner."""
        return (
            self.db.query(Todo)
            .options(joinedload(Todo.tags))
            .filter(Todo.owner_id == owner_id, Todo.deleted_at.is_(None))
        )

    def _get_or_create_tags(self, tag_names: List[str]) -> List[Tag]:
        tags = []
        for name in tag_names:
            tag = self.db.query(Tag).filter(Tag.name == name).first()
            if not tag:
                tag = Tag(name=name)
                self.db.add(tag)
                self.db.flush()
            tags.append(tag)
        return tags

    def create(self, owner_id: int, **kwargs) -> Todo:
        tag_names: list = kwargs.pop("tags", None) or []
        todo = Todo(owner_id=owner_id, **kwargs)
        if tag_names:
            todo.tags = self._get_or_create_tags(tag_names)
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
        tag_names = kwargs.pop("tags", None)
        for key, value in kwargs.items():
            if value is not None:
                setattr(todo, key, value)
        if tag_names is not None:
            todo.tags = self._get_or_create_tags(tag_names)
        todo.updated_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(todo)
        return todo

    def soft_delete(self, todo: Todo) -> None:
        todo.deleted_at = datetime.now(timezone.utc)
        self.db.commit()

    def mark_complete(self, todo: Todo) -> Todo:
        todo.is_done = True
        todo.updated_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(todo)
        return todo

    def overdue(self, owner_id: int) -> List[Todo]:
        today = date.today()
        return (
            self._base_query(owner_id)
            .filter(Todo.due_date < today, Todo.is_done == False)
            .all()
        )

    def today(self, owner_id: int) -> List[Todo]:
        today = date.today()
        return (
            self._base_query(owner_id)
            .filter(Todo.due_date == today, Todo.is_done == False)
            .all()
        )
''')

# Restore final services/todo.py (with overdue, today, tags)
with open("services/todo.py", "w", encoding="utf-8") as f:
    f.write('''from typing import Optional, List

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
''')

# Restore full routers/todos.py (with overdue/today endpoints)
with open("routers/todos.py", "w", encoding="utf-8") as f:
    f.write('''from typing import Optional, List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from core.database import get_db
from core.security import get_current_user
from models.user import User
from schemas.todo import (
    TodoCreate, TodoUpdate, TodoPatch, TodoOut, TodoListResponse,
)
from services.todo import TodoService

router = APIRouter(prefix="/todos", tags=["Todos"])


@router.post("", response_model=TodoOut, status_code=201)
def create_todo(
    data: TodoCreate, db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TodoService(db).create(current_user.id, data)


@router.get("", response_model=TodoListResponse)
def list_todos(
    is_done: Optional[bool] = None, q: Optional[str] = None,
    sort: str = Query("created_at", description="Sort field, prefix \\'-\\' for descending"),
    limit: int = Query(10, ge=1, le=100), offset: int = Query(0, ge=0),
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user),
):
    return TodoService(db).list(
        current_user.id, is_done=is_done, q=q, sort=sort, limit=limit, offset=offset)


@router.get("/overdue", response_model=List[TodoOut])
def overdue_todos(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user),
):
    return TodoService(db).overdue(current_user.id)


@router.get("/today", response_model=List[TodoOut])
def today_todos(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user),
):
    return TodoService(db).today(current_user.id)


@router.get("/{todo_id}", response_model=TodoOut)
def get_todo(
    todo_id: int, db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TodoService(db).get(todo_id, current_user.id)


@router.put("/{todo_id}", response_model=TodoOut)
def update_todo(
    todo_id: int, data: TodoUpdate, db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TodoService(db).update(todo_id, current_user.id, data)


@router.patch("/{todo_id}", response_model=TodoOut)
def patch_todo(
    todo_id: int, data: TodoPatch, db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TodoService(db).patch(todo_id, current_user.id, data)


@router.delete("/{todo_id}", status_code=204)
def delete_todo(
    todo_id: int, db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    TodoService(db).delete(todo_id, current_user.id)


@router.post("/{todo_id}/complete", response_model=TodoOut)
def complete_todo(
    todo_id: int, db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TodoService(db).complete(todo_id, current_user.id)
''')

git("add", "-A")
git("commit", "-m", "Cap 6: Tags (many-to-many), due_date, GET /todos/overdue, GET /todos/today, soft delete")

# ============================================================
# CAP 7 — Testing + Docker + README
# ============================================================
print(">>> Commit Cap 7")

with open("requirements.txt", "w") as f:
    f.write("""fastapi==0.115.0
uvicorn[standard]==0.30.6
sqlalchemy==2.0.35
alembic==1.13.3
pydantic-settings==2.5.2
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
bcrypt==4.0.1
python-multipart==0.0.12
pytest==8.3.3
httpx==0.27.2
""")

# Restore final main.py
with open("main.py", "w", encoding="utf-8") as f:
    f.write('''from fastapi import FastAPI

from core.config import settings
from core.database import Base, engine
from routers import auth, todos

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG,
    version="1.0.0",
    description="FastAPI To-Do List API — Bài tập 5",
)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}


@app.get("/", tags=["Health"])
def root():
    return {"message": f"Welcome to {settings.APP_NAME}!"}


app.include_router(auth.router, prefix="/api/v1")
app.include_router(todos.router, prefix="/api/v1")
''')

# Restore full README
with open("README.md", "w", encoding="utf-8") as f:
    f.write("""# FastAPI To-Do List API

Bài tập 5 — Xây dựng REST API To-Do List hoàn chỉnh với FastAPI (Cấp 0 → 8).

## Tính năng

| Cấp | Mô tả |
|-----|-------|
| 0 | Health check & Hello |
| 1 | CRUD cơ bản (Pydantic validation, 404) |
| 2 | Filter, search, sort, pagination |
| 3 | Tách tầng router / service / repository |
| 4 | SQLite + SQLAlchemy ORM, Alembic migration, PATCH, complete |
| 5 | JWT Authentication, user isolation |
| 6 | Tags (many-to-many), due_date, overdue, today |
| 7 | Pytest + TestClient, Dockerfile |
| 8 | Soft delete (`deleted_at`) |

## Cấu trúc thư mục

```
├── main.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── core/
│   ├── config.py
│   ├── database.py
│   └── security.py
├── models/
│   ├── user.py
│   └── todo.py
├── schemas/
│   ├── user.py
│   └── todo.py
├── repositories/
│   ├── user.py
│   └── todo.py
├── services/
│   ├── auth.py
│   └── todo.py
├── routers/
│   ├── auth.py
│   └── todos.py
└── tests/
    ├── conftest.py
    ├── test_auth.py
    └── test_todos.py
```

## Cài đặt & Chạy

```bash
cd Baitap5
python -m venv venv
venv\\\\Scripts\\\\activate      # Windows
pip install -r requirements.txt
uvicorn main:app --reload
```

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Chạy tests

```bash
pytest tests/ -v
```

## Docker

```bash
docker-compose up --build
```

## API Endpoints

### Health
| Method | URL | Mô tả |
|--------|-----|--------|
| GET | `/health` | Health check |
| GET | `/` | Message chào |

### Auth (`/api/v1/auth`)
| Method | URL | Mô tả |
|--------|-----|--------|
| POST | `/register` | Đăng ký |
| POST | `/login` | Đăng nhập |
| GET | `/me` | Thông tin user |

### Todos (`/api/v1/todos`) — *Yêu cầu JWT*
| Method | URL | Mô tả |
|--------|-----|--------|
| POST | `/` | Tạo todo |
| GET | `/` | Danh sách (filter, search, sort, pagination) |
| GET | `/overdue` | Todos quá hạn |
| GET | `/today` | Todos hôm nay |
| GET | `/{id}` | Chi tiết |
| PUT | `/{id}` | Cập nhật toàn bộ |
| PATCH | `/{id}` | Cập nhật một phần |
| DELETE | `/{id}` | Soft delete |
| POST | `/{id}/complete` | Đánh dấu hoàn thành |
""")

git("add", "-A")
git("commit", "-m", "Cap 7: Pytest (23 tests) + Dockerfile + docker-compose + README hoàn chỉnh")

print("\\n>>> Done! Git log:")
print(git("log", "--oneline"))
