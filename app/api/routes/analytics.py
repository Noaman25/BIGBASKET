from fastapi import APIRouter, HTTPException
from app.core.data_loader import df
from app.schemas.analytic import BrandSummary

router = APIRouter()
@router.get("/analytics/brands", response_model=BrandSummary)
def brand_summary(brand: str):

    brand_normalized = brand.lower().replace(" ", "")

    filtered_df = df[
        df["brand"]
        .str.lower()
        .str.replace(" ", "", regex=False)
        == brand_normalized
    ]

    if filtered_df.empty:
        raise HTTPException(
            status_code=404,
            detail="Brand not found"
        )

    total_items = len(filtered_df)

    average_rating = round(
        filtered_df["rating"].mean(),
        2
    )

    most_common_sub_category = (
        filtered_df["sub_category"]
        .mode()[0]
    )

    return {
        "brand": brand,
        "total_items": total_items,
        "average_rating": average_rating,
        "most_common_sub_category": most_common_sub_category
    }