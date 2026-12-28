from pydantic import BaseModel


class Ball(BaseModel):
    id: int
    name: str
    name_fr: str
    purchase_price: int
    sell_price: int
