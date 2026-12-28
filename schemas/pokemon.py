from typing import List, Optional
from pydantic import BaseModel


class Pokemon(BaseModel):
    number: int
    name: str
    name_fr: str
    types: List[str]
    image_url: str
    height: int                         #En centimètres
    weight: int                         #En grammes
    evolves_from_number: Optional[int] = None

class PokemonType(BaseModel):
    id: int
    name: str
    name_fr: str

class PokemonEvolution(BaseModel):
    number: int
    name: str
    evolutions: List["PokemonEvolution"]
