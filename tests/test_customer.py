import pytest

from services.customer_service import CustomerService


class TestCreate:
    def test_success(self, customer_service):
        customer = customer_service.create(
            name="Mike", email="miktison@mail.hu", phoneNumber="5"
        )
        assert customer.id > 0
        assert customer.name == "Mike"
        assert customer.email == "miktison@mail.hu"
        assert customer.phoneNumber == "5"

    def test_success_default_phoneNumber(self, customer_service):
        customer = customer_service.create(
            name="Mike", email="miktison@mail.hu", phoneNumber="00000000"
        )
        assert customer.phoneNumber == "00000000"

    def test_fail_empty_name(self, customer_service):
        with pytest.raises(ValueError, match="name must not be empty"):
            customer_service.create(
                name="", email="miktison@mail.hu", phoneNumber="00000000"
            )

    def test_fail_empty_email(self, customer_service):
        with pytest.raises(ValueError, match="email must be a valid address"):
            customer_service.create(name="Widget", email="", phoneNumber="00000000")


class TestGetAll:
    def test_success_with_items(self, customer_service: CustomerService):
        customer_service.create(name="A", email="alison@mail.hu", phoneNumber="1234")
        customer_service.create(name="B", email="bob@mail.hu", phoneNumber="5678")
        items = customer_service.get_all()
        assert len(items) == 2
        assert items[0].name == "A"
        assert items[1].name == "B"

    def test_success_empty_table(self, customer_service: CustomerService):
        items = customer_service.get_all()
        assert items == []


class TestGetById:
    def test_success(self, customer_service: CustomerService):
        created = customer_service.create(
            name="Mike", email="miktison@mail.hu", phoneNumber="00000000"
        )
        item = customer_service.get_by_id(created.id)
        assert item.id == created.id
        assert item.name == "Mike"

    def test_fail_not_found(self, customer_service: CustomerService):
        with pytest.raises(LookupError, match="not found"):
            customer_service.get_by_id(999)


class TestUpdate:
    def test_success(self, customer_service: CustomerService):
        created = customer_service.create(
            name="Old", email="old@mail.hu", phoneNumber="1234"
        )
        updated = customer_service.update(
            created.id, name="New", email="miktison@mail.hu", phoneNumber="00000000"
        )
        assert updated.name == "New"
        assert updated.email == "miktison@mail.hu"
        assert updated.phoneNumber == "00000000"

    def test_fail_not_found(self, customer_service: CustomerService):
        with pytest.raises(LookupError, match="not found"):
            customer_service.update(999, name="X", email="unknown", phoneNumber="12")

    def test_fail_empty_name(self, customer_service: CustomerService):
        created = customer_service.create(
            name="Mike", email="miktison@mail.hu", phoneNumber="00000000"
        )
        with pytest.raises(ValueError, match="name must not be empty"):
            customer_service.update(
                created.id, name="  ", email="miktison@mail.hu", phoneNumber="0"
            )

    def test_fail_empty_email(self, customer_service: CustomerService):
        created = customer_service.create(
            name="Mike", email="miktison@mail.hu", phoneNumber="00000000"
        )
        with pytest.raises(ValueError, match="email must be a valid address"):
            customer_service.update(
                created.id, name="Widget", email="  ", phoneNumber="0"
            )
