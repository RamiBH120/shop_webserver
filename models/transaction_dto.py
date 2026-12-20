from dataclasses import dataclass


@dataclass
class TransactionItem:
    id: int
    item_id: str
    quantity: int
    sale_price: float
    total_amount: float
    customer_id: int | None = None


@dataclass
class Transaction:
    id: int
    items: list[TransactionItem]
    canceled: bool
    customer_id: int | None = None
