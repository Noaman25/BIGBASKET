from pydantic import BaseModel


class Product(BaseModel):
    index: int
    product: str
    category: str
    sub_category: str
    brand: str
    sale_price: float
    market_price: float
    type: str
    rating: float
    description: str