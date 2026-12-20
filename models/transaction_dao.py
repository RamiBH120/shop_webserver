import sqlite3

from .transaction_dto import Transaction, TransactionItem


class TransactionDAO:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # --- helpers ---

    def _fetch_items(self, conn, transaction_id: int) -> list[TransactionItem]:
        rows = conn.execute(
            "SELECT * FROM transaction_items WHERE transaction_id = ?",
            (transaction_id,),
        ).fetchall()
        return [
            TransactionItem(
                id=r["id"],
                item_id=r["item_id"],
                quantity=r["quantity"],
                sale_price=r["sale_price"],
                total_amount=r["total_amount"],
                customer_id=r["customer_id"],
            )
            for r in rows
        ]

    def _row_to_transaction(self, conn, row) -> Transaction:
        return Transaction(
            id=row["id"],
            items=self._fetch_items(conn, row["id"]),
            canceled=bool(row["canceled"]),
            customer_id=row["customer_id"],
        )

    def create(
        self, items: list[TransactionItem], customer_id: int | None = None
    ) -> Transaction:
        conn = self._connect()
        try:
            cur = conn.execute(
                "INSERT INTO transactions (canceled, customer_id) VALUES (0, ?)",
                (customer_id,),
            )
            txn_id = cur.lastrowid
            for item in items:
                conn.execute(
                    "INSERT INTO transaction_items "
                    "(transaction_id, item_id, quantity, sale_price, total_amount) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (
                        txn_id,
                        item.item_id,
                        item.quantity,
                        item.sale_price,
                        item.quantity * item.sale_price,
                    ),
                )
            conn.commit()
            row = conn.execute(
                "SELECT * FROM transactions WHERE id = ?", (txn_id,)
            ).fetchone()
            return self._row_to_transaction(conn, row)
        finally:
            conn.close()

    def find_all(self, canceled: bool | None = None) -> list[Transaction]:
        conn = self._connect()
        if canceled is None:
            rows = conn.execute("SELECT * FROM transactions ORDER BY id").fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM transactions WHERE canceled = ? ORDER BY id",
                (1 if canceled else 0,),
            ).fetchall()
        result = [self._row_to_transaction(conn, r) for r in rows]
        conn.close()
        return result

    def find_by_id(self, transaction_id: int) -> Transaction | None:
        conn = self._connect()
        row = conn.execute(
            "SELECT * FROM transactions WHERE id = ?", (transaction_id,)
        ).fetchone()
        if row is None:
            conn.close()
            return None
        txn = self._row_to_transaction(conn, row)
        conn.close()
        return txn

    def mark_canceled(self, transaction_id: int) -> bool:
        conn = self._connect()
        cur = conn.execute(
            "UPDATE transactions SET canceled = 1 WHERE id = ? AND canceled = 0",
            (transaction_id,),
        )
        conn.commit()
        conn.close()
        return cur.rowcount > 0
