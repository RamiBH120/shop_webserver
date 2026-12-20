from models.item_dao import ItemDAO
from models.transaction_dao import TransactionDAO
from models.transaction_dto import Transaction, TransactionItem


class ConflictError(Exception):
    pass


class TransactionService:
    def __init__(self, txn_dao: TransactionDAO, item_dao: ItemDAO):
        self.txn_dao = txn_dao
        self.item_dao = item_dao

    def list(self, canceled: bool | None = None) -> list[Transaction]:
        return self.txn_dao.find_all(canceled)

    def get_by_id(self, transaction_id: int) -> Transaction:
        txn = self.txn_dao.find_by_id(transaction_id)
        if txn is None:
            raise LookupError(f"Transaction {transaction_id} not found")
        return txn

    def create(self, items: list[dict], customer_id: int | None = None) -> Transaction:
        if not items:
            raise ValueError("items list must not be empty")

        validated: list[TransactionItem] = []
        for entry in items:
            item_id = entry.get("itemId")
            quantity = entry.get("quantity")
            sale_price = entry.get("salePrice")

            if item_id is None or quantity is None or sale_price is None:
                raise ValueError("each item requires itemId, quantity, and salePrice")

            if not isinstance(item_id, str):
                raise TypeError("itemId must be an string")
            if not isinstance(quantity, int):
                raise TypeError("quantity must be an integer")
            if not isinstance(sale_price, (int, float)):
                raise TypeError("salePrice must be a number")
            if quantity <= 0:
                raise ValueError("quantity must be positive")
            if sale_price <= 0:
                raise ValueError("salePrice must be positive")

            item = self.item_dao.find_by_id(item_id)
            if item is None:
                raise ValueError(f"Item {item_id} not found")

            validated.append(
                TransactionItem(
                    id=0,
                    item_id=item_id,
                    quantity=quantity,
                    sale_price=sale_price,
                    total_amount=quantity * sale_price,
                )
            )

        return self.txn_dao.create(validated, customer_id=customer_id)

    def cancel(self, transaction_id: int) -> Transaction | None:
        txn = self.txn_dao.find_by_id(transaction_id)
        if txn is None:
            raise LookupError(f"Transaction {transaction_id} not found")
        if txn.canceled:
            raise ConflictError(f"Transaction {transaction_id} is already canceled")

        self.txn_dao.mark_canceled(transaction_id)
        return self.txn_dao.find_by_id(transaction_id)
