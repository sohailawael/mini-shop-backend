from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.auth_service import register_user, login_user

router = APIRouter(tags=["Auth"])

# مخزن مؤقت لحين ربط الداتابيز مع الشخص الأول
users_db: list[dict] = []


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    role: str = "customer"


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/register", status_code=201)
def register(payload: RegisterRequest):
    user = register_user(users_db, payload.name, payload.email, payload.password, payload.role)
    if not user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return {"message": "User registered successfully", "user": user}


@router.post("/login")
def login(payload: LoginRequest):
    user = login_user(users_db, payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"message": "Login successful", "user": user}