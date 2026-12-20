import sqlite3

import pytest

from models.customer_dao import CustomerDAO
from models.item_dao import ItemDAO
from models.transaction_dao import TransactionDAO
from services.customer_service import CustomerService
from services.item_service import ItemService
from services.transaction_service import TransactionService


@pytest.fixture
def db_file(tmp_path):
    db = tmp_path / "test.db"
    conn = sqlite3.connect(str(db))
    conn.executescript("""
        CREATE TABLE items (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INT NOT NULL DEFAULT 0
        );
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            name TEXT NOT NULL, 
            email TEXT NOT NULL, 
            phoneNumber TEXT DEFAULT "00000000"
        );
        CREATE TABLE transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            canceled INTEGER NOT NULL DEFAULT 0,
            customer_id INTEGER REFERENCES customers(id)
        );
        CREATE TABLE transaction_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            transaction_id INTEGER NOT NULL REFERENCES transactions(id), 
            item_id INTEGER NOT NULL REFERENCES items(id), 
            quantity INT NOT NULL, 
            sale_price REAL NOT NULL, 
            total_amount REAL NOT NULL, 
            customer_id INTEGER REFERENCES customers(id)
        )
    """)
    conn.commit()
    conn.close()
    return str(db)


@pytest.fixture
def item_dao(db_file):
    return ItemDAO(db_file)


@pytest.fixture
def item_service(item_dao):
    return ItemService(item_dao)


@pytest.fixture
def customer_dao(db_file):
    return CustomerDAO(db_file)


@pytest.fixture
def customer_service(customer_dao):
    return CustomerService(customer_dao)


@pytest.fixture
def transaction_dao(db_file):
    return TransactionDAO(db_file)


@pytest.fixture
def transaction_service(transaction_dao, item_dao):
    return TransactionService(transaction_dao, item_dao)
