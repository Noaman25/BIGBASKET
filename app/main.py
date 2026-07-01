from app.api.routes.receipt import router as receipt_router
from fastapi import FastAPI
from app.api.routes.products import router as products_router
from app.api.routes.analytics import router as analytics_router

app = FastAPI()

app.include_router(receipt_router)

app.include_router(products_router)
app.include_router(analytics_router)


@app.get("/")
def root():
    return {"message": "BIGBASKET API is Running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}