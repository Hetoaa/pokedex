from typing import Optional
from pydantic import BaseModel


class Attack(BaseModel):
    id: int
    name: str
    name_fr: str
    type: str
    power: Optional[int] = None
    accuracy: Optional[int] = None
    pp: Optional[int] = None
