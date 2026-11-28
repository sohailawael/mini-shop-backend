def add_product_review(
    reviews_store: list[dict],
    products_store: list[dict],
    product_id: int,
    user_id: int,
    rating: int,
    comment: str | None = None,
) -> dict | None:
    product_exists = any(p["id"] == product_id for p in products_store)
    if not product_exists:
        return None

    new_id = max([r["id"] for r in reviews_store], default=0) + 1
    new_review = {
        "id": new_id,
        "product_id": product_id,
        "user_id": user_id,
        "rating": rating,
        "comment": comment,
    }
    reviews_store.append(new_review)
    return new_review


def get_product_reviews(reviews_store: list[dict], product_id: int) -> dict:
    product_reviews = [r for r in reviews_store if r["product_id"] == product_id]
    count = len(product_reviews)
    average_rating = round(sum(r["rating"] for r in product_reviews) / count, 2) if count > 0 else 0.0

    return {
        "product_id": product_id,
        "count": count,
        "average_rating": average_rating,
        "reviews": product_reviews,
    }