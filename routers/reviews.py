from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, field_validator
from routers.products import products_db
from services.reviews_service import add_product_review, get_product_reviews

router = APIRouter(prefix="/products/{product_id}/reviews", tags=["Reviews"])

# مخزن مؤقت لحين ربط الداتابيز مع الشخص الأول
reviews_db: list[dict] = []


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
    created = add_product_review(
        reviews_store=reviews_db,
        products_store=products_db,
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
    product_exists = any(p["id"] == product_id for p in products_db)
    if not product_exists:
        raise HTTPException(status_code=404, detail="Product not found")
    return get_product_reviews(reviews_store=reviews_db, product_id=product_id)