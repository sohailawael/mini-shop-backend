from fastapi import APIRouter, HTTPException, Query, Header
from pydantic import BaseModel, field_validator
from routers.auth import users_db
from services.auth_service import is_admin
from services.products_service import (
    get_all_products,
    get_product_by_id,
    get_low_stock_products,
    create_product,
    update_product,
    delete_product,
)

router = APIRouter(prefix="/products", tags=["Products"])

# مخزن مؤقت لحين ربط الداتابيز مع الشخص الأول
products_db: list[dict] = []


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


def _require_admin(x_user_id: int | None):
    if not is_admin(users_db, x_user_id):
        raise HTTPException(status_code=403, detail="Admin privileges required")


@router.get("")
def list_products(
    category: str | None = None,
    name: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
):
    return get_all_products(
        products_store=products_db,
        category=category,
        name=name,
        min_price=min_price,
        max_price=max_price,
        skip=skip,
        limit=limit,
    )


@router.get("/low-stock")
def low_stock_products(threshold: int = 5):
    return get_low_stock_products(products_store=products_db, threshold=threshold)


@router.get("/{product_id}")
def retrieve_product(product_id: int):
    product = get_product_by_id(products_store=products_db, product_id=product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("", status_code=201)
def add_product(payload: ProductCreate, x_user_id: int | None = Header(default=None)):
    _require_admin(x_user_id)
    return create_product(products_db, payload.name, payload.category, payload.price, payload.stock)


@router.put("/{product_id}")
def edit_product(product_id: int, payload: ProductUpdate, x_user_id: int | None = Header(default=None)):
    _require_admin(x_user_id)
    updated = update_product(products_db, product_id, payload.name, payload.category, payload.price, payload.stock)
    if not updated:
        raise HTTPException(status_code=404, detail="Product not found")
    return updated


@router.delete("/{product_id}")
def remove_product(product_id: int, x_user_id: int | None = Header(default=None)):
    _require_admin(x_user_id)
    deleted = delete_product(products_db, product_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted", "product": deleted}