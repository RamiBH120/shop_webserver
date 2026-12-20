import pytest

from services.item_service import ItemService


class TestCreate:
    def test_success(self, item_service: ItemService):
        item = item_service.create(name="Widget", price=10, quantity=5)
        assert item.id != ""
        assert item.name == "Widget"
        assert item.price == 10
        assert item.quantity == 5

    def test_success_default_quantity(self, item_service: ItemService):
        item = item_service.create(name="Gadget", price=20)
        assert item.quantity == 0

    def test_fail_empty_name(self, item_service: ItemService):
        with pytest.raises(ValueError, match="name must not be empty"):
            item_service.create(name="", price=10)

    def test_fail_negative_price(self, item_service: ItemService):
        with pytest.raises(ValueError, match="price must be positive"):
            item_service.create(name="Widget", price=-5)


class TestGetAll:
    def test_success_with_items(self, item_service: ItemService):
        item_service.create(name="A", price=1)
        item_service.create(name="B", price=2)
        items = item_service.get_all()
        assert len(items) == 2
        assert items[0].name == "A"
        assert items[1].name == "B"

    def test_success_empty_table(self, item_service: ItemService):
        items = item_service.get_all()
        assert items == []


class TestGetById:
    def test_success(self, item_service: ItemService):
        created = item_service.create(name="Widget", price=10)
        item = item_service.get_by_id(created.id)
        assert item.id == created.id
        assert item.name == "Widget"

    def test_fail_not_found(self, item_service: ItemService):
        with pytest.raises(LookupError, match="not found"):
            item_service.get_by_id("999")


class TestUpdate:
    def test_success(self, item_service: ItemService):
        created = item_service.create(name="Old", price=5)
        updated = item_service.update(created.id, name="New", price=99, quantity=3)
        assert updated.name == "New"
        assert updated.price == 99
        assert updated.quantity == 3

    def test_fail_not_found(self, item_service: ItemService):
        with pytest.raises(LookupError, match="not found"):
            item_service.update("999", name="X", price=1, quantity=0)

    def test_fail_empty_name(self, item_service: ItemService):
        created = item_service.create(name="Widget", price=10)
        with pytest.raises(ValueError, match="name must not be empty"):
            item_service.update(created.id, name="  ", price=1, quantity=0)

    def test_fail_negative_price(self, item_service: ItemService):
        created = item_service.create(name="Widget", price=10)
        with pytest.raises(ValueError, match="price must be positive"):
            item_service.update(created.id, name="Widget", price=-1, quantity=0)


class TestDelete:
    def test_success(self, item_service: ItemService):
        created = item_service.create(name="Widget", price=10)
        item_service.delete(created.id)
        assert item_service.get_all() == []

    def test_fail_not_found(self, item_service: ItemService):
        with pytest.raises(LookupError, match="not found"):
            item_service.delete("999")
