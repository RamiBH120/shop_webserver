import os

from fastmcp import FastMCP

from models.customer_dao import CustomerDAO
from models.item_dao import ItemDAO
from models.transaction_dao import TransactionDAO
from services.customer_service import CustomerService
from services.item_service import ItemService
from services.transaction_service import TransactionService

mcp = FastMCP("ShopAPI")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "mydb.db")

item_service = ItemService(ItemDAO(DB_PATH))
customer_service = CustomerService(CustomerDAO(DB_PATH))
transaction_service = TransactionService(TransactionDAO(DB_PATH), ItemDAO(DB_PATH))


# ─── Items ────────────────────────────────────────────────────────────────


@mcp.tool
def create_item(
    name: str, price: float, quantity: int = 0, item_id: str | None = None
) -> dict:
    """Create a new item in the catalog."""
    item = item_service.create(
        name=name, price=price, quantity=quantity, item_id=item_id
    )
    return item.__dict__


@mcp.tool
def list_items(quantity: int | None = None) -> list[dict]:
    """List all items, optionally filtered by quantity."""
    if quantity is not None:
        items = item_service.find_by_quantity(quantity)
    else:
        items = item_service.get_all()
    return [i.__dict__ for i in items]


@mcp.tool
def get_item(item_id: str) -> dict:
    """Get a single item by its ID."""
    return item_service.get_by_id(item_id).__dict__


@mcp.tool
def update_item(item_id: str, name: str, price: float, quantity: int) -> dict:
    """Update an existing item."""
    item = item_service.update(
        item_id=item_id, name=name, price=price, quantity=quantity
    )
    return item.__dict__


@mcp.tool
def delete_item(item_id: str) -> dict:
    """Delete an item by its ID."""
    item_service.delete(item_id)
    return {"message": "deleted"}


# ─── Customers ────────────────────────────────────────────────────────────


@mcp.tool
def create_customer(name: str, email: str, phoneNumber: str) -> dict:
    """Create a new customer."""
    customer = customer_service.create(
        name=name, email=email, phoneNumber=phoneNumber
    )
    return customer.__dict__


@mcp.tool
def list_customers() -> list[dict]:
    """List all customers."""
    customers = customer_service.get_all()
    return [c.__dict__ for c in customers]


@mcp.tool
def get_customer(customer_id: int) -> dict:
    """Get a single customer by ID."""
    return customer_service.get_by_id(customer_id).__dict__


@mcp.tool
def update_customer(customer_id: int, name: str, email: str, phoneNumber: str) -> dict:
    """Update an existing customer."""
    customer = customer_service.update(
        customer_id=customer_id, name=name, email=email, phoneNumber=phoneNumber
    )
    return customer.__dict__


# ─── Transactions ─────────────────────────────────────────────────────────


@mcp.tool
def create_transaction(items: list[dict], customer_id: int | None = None) -> dict:
    """Record a new sale transaction.

    Each entry in items requires: itemId (str), quantity (int), salePrice (float).
    Optionally includes customerId (int) at the top level.
    """
    txn = transaction_service.create(items, customer_id=customer_id)
    return _serialize_transaction(txn)


@mcp.tool
def list_transactions(canceled: bool | None = None) -> list[dict]:
    """List all transactions, optionally filtered by cancellation status."""
    txns = transaction_service.list(canceled)
    return [_serialize_transaction(t) for t in txns]


@mcp.tool
def get_transaction(transaction_id: int) -> dict:
    """Get a single transaction by ID."""
    txn = transaction_service.get_by_id(transaction_id)
    return _serialize_transaction(txn)


@mcp.tool
def cancel_transaction(transaction_id: int) -> dict:
    """Cancel a transaction. Fails if already canceled."""
    txn = transaction_service.cancel(transaction_id)
    return _serialize_transaction(txn)


# ─── Serialization helper ─────────────────────────────────────────────────


def _serialize_transaction(t) -> dict:
    result = {
        "id": t.id,
        "items": [
            {
                "itemId": i.item_id,
                "quantity": i.quantity,
                "salePrice": i.sale_price,
            }
            for i in t.items
        ],
        "totalAmount": int(sum(i.quantity * i.sale_price for i in t.items)),
        "canceled": t.canceled,
    }
    if t.customer_id is not None:
        result["customerId"] = t.customer_id
    return result


if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8001)
