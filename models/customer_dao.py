import sqlite3

from .customer_dto import Customer


class CustomerDAO:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _row_to_customer(self, row) -> Customer:
        return Customer(
            id=row["id"],
            name=row["name"],
            email=row["email"],
            phoneNumber=row["phoneNumber"],
        )

    def create(self, customer: Customer) -> Customer:
        conn = self._connect()
        try:
            cur = conn.execute(
                "INSERT INTO customers (name, email, phoneNumber) VALUES (?, ?, ?)",
                (customer.name, customer.email, customer.phoneNumber),
            )
            conn.commit()
        finally:
            conn.close()
        lastrow = cur.lastrowid
        if not lastrow:
            lastrow = 0
        return Customer(
            id=lastrow,
            name=customer.name,
            email=customer.email,
            phoneNumber=customer.phoneNumber,
        )

    # READ all
    def find_all(self) -> list[Customer]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT * FROM customers ORDER BY id").fetchall()
        finally:
            conn.close()
        return [self._row_to_customer(r) for r in rows]

    # READ one
    def find_by_id(self, customer_id: int) -> Customer | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM customers WHERE id = ?", (customer_id,)
            ).fetchone()
        finally:
            conn.close()
        return self._row_to_customer(row) if row else None

    # UPDATE
    def update(self, customer_id: int, customer: Customer) -> bool:
        conn = self._connect()
        try:
            cur = conn.execute(
                "UPDATE customers SET name=?, email=?, phoneNumber=? WHERE id=?",
                (customer.name, customer.email, customer.phoneNumber, customer_id),
            )
            conn.commit()
        finally:
            conn.close()
        return cur.rowcount > 0
