import pytest

from services.customer_service import CustomerService
from services.item_service import ItemService
from services.transaction_service import ConflictError, TransactionService


def _make_item(item_service: ItemService, name="Widget", price=10):
    """Helper: create a catalog item to reference in transactions."""
    return item_service.create(name=name, price=price, quantity=1)


class TestList:
    def test_success_all(
        self, transaction_service: TransactionService, item_service: ItemService
    ):
        item = _make_item(item_service)
        transaction_service.create(
            [{"itemId": item.id, "quantity": 2, "salePrice": 10}]
        )
        transaction_service.create([{"itemId": item.id, "quantity": 1, "salePrice": 5}])
        result = transaction_service.list()
        assert len(result) == 2
        assert all(t.canceled is False for t in result)

    def test_success_filtered_canceled(self, transaction_service, item_service):
        item = _make_item(item_service)
        t1 = transaction_service.create(
            [{"itemId": item.id, "quantity": 1, "salePrice": 10}]
        )
        transaction_service.create(
            [{"itemId": item.id, "quantity": 1, "salePrice": 10}]
        )
        transaction_service.cancel(t1.id)

        canceled_only = transaction_service.list(canceled=True)
        not_canceled = transaction_service.list(canceled=False)

        assert len(canceled_only) == 1
        assert canceled_only[0].id == t1.id
        assert len(not_canceled) == 1
        assert not_canceled[0].id != t1.id

    def test_success_empty(self, transaction_service):
        assert transaction_service.list() == []


class TestGetById:
    def test_success(self, transaction_service, item_service):
        item = _make_item(item_service)
        created = transaction_service.create(
            [{"itemId": item.id, "quantity": 3, "salePrice": 7}]
        )
        fetched = transaction_service.get_by_id(created.id)
        assert fetched.id == created.id
        assert fetched.canceled is False
        assert len(fetched.items) == 1
        assert fetched.items[0].quantity == 3
        assert fetched.items[0].sale_price == 7
        assert fetched.items[0].total_amount == 21

    def test_fail_not_found(self, transaction_service):
        with pytest.raises(LookupError, match="not found"):
            transaction_service.get_by_id(999)


class TestCreate:
    def test_success(self, transaction_service, item_service):
        item = _make_item(item_service)
        txn = transaction_service.create(
            [{"itemId": item.id, "quantity": 2, "salePrice": 15}]
        )
        assert txn.id > 0
        assert txn.canceled is False
        assert len(txn.items) == 1
        assert txn.items[0].item_id == item.id
        assert txn.items[0].total_amount == 30

    def test_success_with_customer(
        self,
        transaction_service: TransactionService,
        item_service: ItemService,
        customer_service: CustomerService,
    ):
        item = _make_item(item_service)
        customer = customer_service.create(
            name="Alice", email="alice@example.com", phoneNumber="1234"
        )
        txn = transaction_service.create(
            [{"itemId": item.id, "quantity": 1, "salePrice": 10}],
            customer_id=customer.id,
        )

        print(f"customer.{customer}, txn.{txn}")
        assert txn.customer_id == customer.id

    def test_success_multiple_items(self, transaction_service, item_service):
        i1 = _make_item(item_service, "A", 10)
        i2 = _make_item(item_service, "B", 20)
        txn = transaction_service.create(
            [
                {"itemId": i1.id, "quantity": 2, "salePrice": 10},
                {"itemId": i2.id, "quantity": 1, "salePrice": 20},
            ]
        )
        assert len(txn.items) == 2
        assert txn.items[0].total_amount == 20
        assert txn.items[1].total_amount == 20

    def test_fail_empty_items(self, transaction_service):
        with pytest.raises(ValueError, match="must not be empty"):
            transaction_service.create([])

    def test_fail_missing_fields(self, transaction_service, item_service):
        _make_item(item_service)
        with pytest.raises(
            ValueError, match="requires itemId, quantity, and salePrice"
        ):
            transaction_service.create([{"itemId": 1}])

    def test_fail_zero_quantity(self, transaction_service, item_service):
        item = _make_item(item_service)
        with pytest.raises(ValueError, match="quantity must be positive"):
            transaction_service.create(
                [{"itemId": item.id, "quantity": 0, "salePrice": 10}]
            )

    def test_fail_negative_price(self, transaction_service, item_service):
        item = _make_item(item_service)
        with pytest.raises(ValueError, match="salePrice must be positive"):
            transaction_service.create(
                [{"itemId": item.id, "quantity": 1, "salePrice": -5}]
            )

    def test_fail_item_not_found(self, transaction_service):
        with pytest.raises(ValueError, match="not found"):
            transaction_service.create(
                [{"itemId": "999", "quantity": 1, "salePrice": 10}]
            )


class TestCancel:
    def test_success(self, transaction_service, item_service):
        item = _make_item(item_service)
        created = transaction_service.create(
            [{"itemId": item.id, "quantity": 1, "salePrice": 10}]
        )
        result = transaction_service.cancel(created.id)
        assert result.canceled is True
        assert result.id == created.id

    def test_fail_not_found(self, transaction_service):
        with pytest.raises(LookupError, match="not found"):
            transaction_service.cancel(999)

    def test_fail_already_canceled(self, transaction_service, item_service):
        item = _make_item(item_service)
        created = transaction_service.create(
            [{"itemId": item.id, "quantity": 1, "salePrice": 10}]
        )
        transaction_service.cancel(created.id)
        with pytest.raises(ConflictError, match="already canceled"):
            transaction_service.cancel(created.id)
