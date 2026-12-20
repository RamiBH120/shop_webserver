import re

from models.customer_dao import CustomerDAO
from models.customer_dto import Customer

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class CustomerService:
    def __init__(self, dao: CustomerDAO):
        self.dao = dao

    """ def create(self, name: str, email: str, phoneNumber: str) -> Customer:
        if not name or not name.strip():
            raise ValueError("name must not be empty")
        if not email or not email.strip():
            raise ValueError("email must be provided")
        customer = Customer(
            id=0, name=name.strip(), email=email.strip(), phoneNumber=phoneNumber
        )
        return self.dao.create(customer) """

    def get_all(self) -> list[Customer]:
        return self.dao.find_all()

    def get_by_id(self, customer_id: int) -> Customer:
        customer = self.dao.find_by_id(customer_id)
        if customer is None:
            raise LookupError(f"Customer {customer_id} not found")
        return customer

    def update(
        self, customer_id: int, name: str, email: str, phoneNumber: str
    ) -> Customer:
        if not name or not name.strip():
            raise ValueError("name must not be empty")
        if not email or not email.strip():
            raise ValueError("email must be a valid address")
        customer = Customer(
            id=customer_id,
            name=name.strip(),
            email=email.strip(),
            phoneNumber=phoneNumber,
        )
        if not self.dao.update(customer_id, customer):
            raise LookupError(f"Customer {customer_id} not found")
        return customer

    def create(self, name: str, email: str, phoneNumber: str) -> Customer:
        if not name or not name.strip():
            raise ValueError("name must not be empty")
        if not email or not _EMAIL_RE.match(email):
            raise ValueError("email must be a valid address")
        if not phoneNumber or not phoneNumber.strip():
            raise ValueError("phoneNumber must not be empty")
        customer = Customer(
            id=0, name=name.strip(), email=email, phoneNumber=phoneNumber
        )
        return self.dao.create(customer)
