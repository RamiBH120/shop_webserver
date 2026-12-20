from models.item_dao import ItemDAO
from models.item_dto import Item


class ItemService:
    def __init__(self, dao: ItemDAO):
        self.dao = dao

    def create(
        self, name: str, price: float, quantity: int = 0, item_id: str | None = None
    ) -> Item:
        if not name or not name.strip():
            raise ValueError("name must not be empty")
        if not isinstance(price, (int, float)) or price <= 0:
            raise ValueError("price must be positive number")
        if not isinstance(quantity, int) or quantity < 0:
            raise ValueError("quantity must be a non-negative integer")
        item = Item(id=item_id or "", name=name.strip(), price=price, quantity=quantity)
        return self.dao.create(item)

    def get_all(self) -> list[Item]:
        return self.dao.find_all()

    def get_by_id(self, item_id: str) -> Item:
        item = self.dao.find_by_id(item_id)
        if item is None:
            raise LookupError(f"Item {item_id} not found")
        return item

    def find_by_quantity(self, quantity: int) -> list[Item]:
        return self.dao.find_by_quantity(quantity)

    def update(self, item_id: str, name: str, price: float, quantity: int) -> Item:
        if not name or not name.strip():
            raise ValueError("name must not be empty")
        if not isinstance(price, (int, float)) or price <= 0:
            raise ValueError("price must be positive number")
        if not isinstance(quantity, int) or quantity < 0:
            raise ValueError("quantity must be a non-negative integer")
        item = Item(id=item_id, name=name.strip(), price=price, quantity=quantity)
        if not self.dao.update(item_id, item):
            raise LookupError(f"Item {item_id} not found")
        return item

    def delete(self, item_id: str) -> None:
        if not self.dao.delete(item_id):
            raise LookupError(f"Item {item_id} not found")
