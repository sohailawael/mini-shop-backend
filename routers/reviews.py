from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, field_validator
from db.operations import get_all_products
from services.reviews_service import add_product_review, get_product_reviews

router = APIRouter(prefix="/products/{product_id}/reviews", tags=["Reviews"])


reviews_db: list[dict] = []


def _products_store_from_db() -> list[dict]:
    return [p.__dict__ for p in get_all_products()]


class ReviewCreate(BaseModel):
    user_id: int
    rating: int
    comment: str | None = None

    @field_validator("rating")
    @classmethod
    def validate_rating(cls, value: int):
        if value < 1 or value > 5:
            raise ValueError("Rating must be between 1 and 5")
        return value


@router.post("", status_code=201)
def create_review(product_id: int, payload: ReviewCreate):
    products_store = _products_store_from_db()
    created = add_product_review(
        reviews_store=reviews_db,
        products_store=products_store,
        product_id=product_id,
        user_id=payload.user_id,
        rating=payload.rating,
        comment=payload.comment,
    )
    if not created:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Review added", "review": created}


@router.get("")
def list_product_reviews(product_id: int):
    products_store = _products_store_from_db()
    product_exists = any(p["id"] == product_id for p in products_store)
    if not product_exists:
        raise HTTPException(status_code=404, detail="Product not found")
    return get_product_reviews(reviews_store=reviews_db, product_id=product_id)