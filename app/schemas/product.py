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

class ProductResponse(BaseModel):
        current_page: int
        page_size: int
        total_records: int
        total_pages: int
        products: list[Product]