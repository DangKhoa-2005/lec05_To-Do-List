# FastAPI To-Do List API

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
venv\\Scripts\\activate      # Windows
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
