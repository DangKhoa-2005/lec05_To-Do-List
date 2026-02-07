"""Cap 0 — Hello FastAPI: API tối thiểu chạy được."""
from fastapi import FastAPI

app = FastAPI(title="ToDo API", version="0.1.0")


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}


@app.get("/", tags=["Health"])
def root():
    return {"message": "Welcome to ToDo API!"}
