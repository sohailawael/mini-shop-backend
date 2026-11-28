

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator
from service import (
    register_user,
    login_user,
    get_all_products,
    get_product_by_id,
    get_low_stock_products,
    create_product,
    update_product,
    delete_product,
)

from fastapi import FastAPI
from routers import auth, products, reviews

app = FastAPI(title="Mini Shop Makeup API - Auth, Products & Reviews")

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(reviews.router)

class LoginRequest(BaseModel):
    email: str
    password: str


class ProductCreate(BaseModel):
    name: str
    category: str
    price: float
    stock: int
    @field_validator("price")
    @classmethod
    def validate_price(cls, value: float):
        if value <= 0:
            raise ValueError("Price must be greater than 0")
        return value

    @field_validator("stock")
    @classmethod
    def validate_stock(cls, value: int):
        if value < 0:
            raise ValueError("Stock cannot be negative")
        return value
 
class ProductUpdate(BaseModel):
    name: str
    category: str
    price: float
    stock: int
    @field_validator("price")
    @classmethod
    def validate_price(cls, value: float):
        if value <= 0:
            raise ValueError("Price must be greater than 0")
        return value

    @field_validator("stock")
    @classmethod
    def validate_stock(cls, value: int):
        if value < 0:
            raise ValueError("Stock cannot be negative")
        return value

@app.post("/register")
def register(data: RegisterRequest):
    user = register_user(data.name, data.email, data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return {"message": "User registered successfully", "user": user}


@app.post("/login")
def login(data: LoginRequest):
    user = login_user(data.email, data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"message": "Login successful", "user": user}


@app.get("/products")
def list_products(category: str | None = None, name: str | None = None):
    return get_all_products(category=category, name=name)

@app.get("/products/low-stock")
def low_stock_products(threshold: int = 5):
    return get_low_stock_products(threshold=threshold)

@app.get("/products/{product_id}")
def retrieve_product(product_id: int):
    product = get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post("/products", status_code=201)
def add_product(data: ProductCreate):
    return create_product(data.name, data.category, data.price, data.stock)


@app.put("/products/{product_id}")
def edit_product(product_id: int, data: ProductUpdate):
    updated = update_product(product_id, data.name, data.category, data.price, data.stock)
    if not updated:
        raise HTTPException(status_code=404, detail="Product not found")
    return updated


@app.delete("/products/{product_id}")
def remove_product(product_id: int):
    deleted = delete_product(product_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted", "product": deleted}
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from core.exceptions import AppError
from routers import cart, orders



@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})



app.include_router(cart.router)
app.include_router(orders.router)

@app.get("/")
def root():
    return {"message": "Mini Shop Makeup API is running"}
