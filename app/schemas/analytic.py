from pydantic import BaseModel


class BrandSummary(BaseModel):
    brand: str
    total_items: int
    average_rating: float
    most_common_sub_category: str