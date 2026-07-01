import math
from fastapi import HTTPException
from fastapi import APIRouter
from app.core.data_loader import df
from app.schemas.product import Product, ProductResponse

router = APIRouter()


@router.get("/products", response_model=ProductResponse)
def get_products(
    category: str = None,
    brand: str = None,
    min_rating: float = None,
    page: int = 1,
    size: int = 10
):
    filtered_df = df

    if category:
        category_normalized = category.lower().replace(" ", "")

        filtered_df = filtered_df[
            filtered_df["category"]
            .str.lower()
            .str.replace(" ", "", regex=False)
            == category_normalized
        ]

    if brand:
        brand_normalized = brand.lower().replace(" ", "")

        filtered_df = filtered_df[
            filtered_df["brand"]
            .str.lower()
            .str.replace(" ", "", regex=False)
            == brand_normalized
        ]

    if min_rating is not None:
        filtered_df = filtered_df[
            filtered_df["rating"] >= min_rating
        ]

    if filtered_df.empty:
        raise HTTPException(
            status_code=404,
            detail="No products found"
        )
    
    total_records = len(filtered_df)

    total_pages = math.ceil(total_records / size)

    start = (page - 1) * size
    end = start + size

    paginated_products = filtered_df.iloc[start:end].to_dict(orient="records")

    start = (page - 1) * size
    end = start + size

    return ProductResponse(
        current_page=page,
        page_size=size,
        total_records=total_records,
        total_pages=total_pages,
        products=paginated_products
    )