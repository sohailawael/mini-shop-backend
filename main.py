from fastapi import FastAPI
from routers import auth, products, reviews

app = FastAPI(title="Mini Shop Makeup API - Auth, Products & Reviews")

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(reviews.router)


@app.get("/")
def root():
    return {"message": "Mini Shop Makeup API is running"}