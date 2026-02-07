from pydantic import BaseModel, EmailStr, Field


# ---------- Request ----------
class UserRegister(BaseModel):
    email: str = Field(..., examples=["user@example.com"])
    password: str = Field(..., min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: str
    password: str


# ---------- Response ----------
class UserOut(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    email: str
    is_active: bool


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
