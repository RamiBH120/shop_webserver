from dataclasses import dataclass


@dataclass
class Item:
    id: str
    name: str
    price: float
    quantity: int
