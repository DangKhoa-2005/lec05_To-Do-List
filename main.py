"""Cap 5 — Authentication + User isolation."""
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
