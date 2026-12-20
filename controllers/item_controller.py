import os
import sqlite3

from flask import Blueprint, jsonify, request

from models.item_dao import ItemDAO
from services.item_service import ItemService

items_bp = Blueprint("items", __name__, url_prefix="/items")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
service = ItemService(ItemDAO(os.path.join(BASE_DIR, "shop.db")))


@items_bp.route("", methods=["POST"])
def create_item():
    data = request.get_json() or {}
    try:
        item = service.create(
            name=data.get("name", ""),
            price=data.get("price", 0),
            quantity=data.get("quantity", 0),
            item_id=data.get("id"),
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except sqlite3.IntegrityError:
        return jsonify({"error": "id already exists"}), 409
    return jsonify(item.__dict__), 201


@items_bp.route("", methods=["GET"])
def list_items():
    quantity = request.args.get("quantity")
    if quantity is not None:
        items = service.find_by_quantity(int(quantity))
    else:
        items = service.get_all()
    return jsonify([i.__dict__ for i in items])


@items_bp.route("/<item_id>", methods=["GET"])
def get_item(item_id):
    try:
        item = service.get_by_id(item_id)
    except LookupError as e:
        return jsonify({"error": str(e)}), 404
    return jsonify(item.__dict__)


@items_bp.route("/<item_id>", methods=["PUT"])
def update_item(item_id):
    data = request.get_json() or {}
    try:
        item = service.update(
            item_id=item_id,
            name=data.get("name", ""),
            price=data.get("price", 0),
            quantity=data.get("quantity", 0),
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except LookupError as e:
        return jsonify({"error": str(e)}), 404
    return jsonify(item.__dict__)


@items_bp.route("/<item_id>", methods=["DELETE"])
def delete_item(item_id):
    try:
        service.delete(item_id)
    except LookupError as e:
        return jsonify({"error": str(e)}), 404
    return jsonify({"message": "deleted"}), 204
