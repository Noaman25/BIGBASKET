from fastapi import HTTPException
from fastapi import APIRouter
from app.core.data_loader import df
from app.schemas.product import Product

router = APIRouter()


@router.get("/products", response_model=list[Product])
def get_products(
    category: str = None,
    brand: str = None,
    min_rating: float = None,
    page: int = 1,
    size: int = 10
):
    filtered_df = df

    if category:
        filtered_df = filtered_df[
            filtered_df["category"].str.lower() == category.lower()
        ]

    if brand:
        filtered_df = filtered_df[
            filtered_df["brand"].str.lower() == brand.lower()
        ]

    if min_rating is not None:
        filtered_df = filtered_df[
            filtered_df["rating"] >= min_rating
        ]

    start = (page - 1) * size
    end = start + size



    if filtered_df.empty:
       raise HTTPException(
        status_code=404,
        detail="No products found"
    )

    return filtered_df.iloc[start:end].to_dict(orient="records")