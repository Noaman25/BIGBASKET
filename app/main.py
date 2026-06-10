from fastapi import FastAPI
from app.api.routes.products import router as products_router

app = FastAPI()

app.include_router(products_router)


@app.get("/")
def root():
    return {"message": "Smart Retail API Running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}