import sqlite3
import uuid

from .item_dto import Item


class ItemDAO:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _row_to_item(self, row) -> Item:
        return Item(
            id=row["id"], name=row["name"], price=row["price"], quantity=row["quantity"]
        )

    def create(self, item: Item) -> Item:
        conn = self._connect()
        try:
            new_id = item.id if item.id else str(uuid.uuid4())
            conn.execute(
                "INSERT INTO items (id, name, price, quantity) VALUES (?, ?, ?, ?)",
                (new_id, item.name, item.price, item.quantity),
            )
            conn.commit()
        finally:
            conn.close()
        return Item(id=new_id, name=item.name, price=item.price, quantity=item.quantity)

    # READ all
    def find_all(self) -> list[Item]:
        conn = self._connect()
        rows = conn.execute("SELECT * FROM items").fetchall()
        conn.close()
        return [self._row_to_item(r) for r in rows]

    # READ one
    def find_by_id(self, item_id: str) -> Item | None:
        conn = self._connect()
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        conn.close()
        return self._row_to_item(row) if row else None

    # UPDATE
    def update(self, item_id: str, item: Item) -> bool:
        conn = self._connect()
        cur = conn.execute(
            "UPDATE items SET name=?, price=?, quantity=? WHERE id=?",
            (item.name, item.price, item.quantity, item_id),
        )
        conn.commit()
        conn.close()
        return cur.rowcount > 0

    # DELETE
    def delete(self, item_id: str) -> bool:
        conn = self._connect()
        cur = conn.execute("DELETE FROM items WHERE id=?", (item_id,))
        conn.commit()
        conn.close()
        return cur.rowcount > 0

    def find_by_quantity(self, quantity: int) -> list[Item]:
        conn = self._connect()
        rows = conn.execute(
            "SELECT * FROM items WHERE quantity = ? ORDER BY id", (quantity,)
        ).fetchall()
        conn.close()
        return [self._row_to_item(r) for r in rows]
