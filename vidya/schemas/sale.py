from datetime import datetime

from pydantic import BaseModel, Field, PositiveFloat, PositiveInt


class SaleCreate(BaseModel):
    product_name: str = Field(min_length=1, max_length=255)
    category: str = Field(min_length=1, max_length=100)
    quantity: PositiveInt
    unit_price: PositiveFloat
    sale_date: datetime


class SaleRead(SaleCreate):
    id: int


class SaleText(BaseModel):
    sale_id: int
    text: str
