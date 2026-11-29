from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, field_validator
from db.operations import (
    get_all_products as db_get_all_products,
    get_product_by_id as db_get_product_by_id,
    create_product as db_create_product,
    update_product_in_db as db_update_product,
    delete_product_from_db as db_delete_product,
)
from services.products_service import (
    get_all_products,
    get_low_stock_products,
)

router = APIRouter(prefix="/products", tags=["Products"])


def _products_store_from_db() -> list[dict]:
    return [p.__dict__ for p in db_get_all_products()]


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


@router.get("")
def list_products(
    category: str | None = None,
    name: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
):
    store = _products_store_from_db()
    return get_all_products(
        products_store=store,
        category=category,
        name=name,
        min_price=min_price,
        max_price=max_price,
        skip=skip,
        limit=limit,
    )


@router.get("/low-stock")
def low_stock_products(threshold: int = 5):
    store = _products_store_from_db()
    return get_low_stock_products(products_store=store, threshold=threshold)


@router.get("/{product_id}")
def retrieve_product(product_id: int):
    product = db_get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product.__dict__


@router.post("", status_code=201)
def add_product(payload: ProductCreate):
    created = db_create_product(payload.name, payload.category, payload.price, payload.stock)
    return created.__dict__


@router.put("/{product_id}")
def edit_product(product_id: int, payload: ProductUpdate):
    updated = db_update_product(product_id, payload.name, payload.category, payload.price, payload.stock)
    if not updated:
        raise HTTPException(status_code=404, detail="Product not found")
    return updated.__dict__


@router.delete("/{product_id}")
def remove_product(product_id: int):
    deleted = db_delete_product(product_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted", "product": deleted.__dict__}