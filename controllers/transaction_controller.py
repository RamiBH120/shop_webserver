import os

from flask import Blueprint, jsonify, request

from models.item_dao import ItemDAO
from models.transaction_dao import TransactionDAO
from services.transaction_service import ConflictError, TransactionService

transactions_bp = Blueprint("transactions", __name__, url_prefix="/transactions")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
service = TransactionService(
    TransactionDAO(os.path.join(BASE_DIR, "shop.db")),
    ItemDAO(os.path.join(BASE_DIR, "shop.db")),
)


def _serialize(t) -> dict:
    return {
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
        **({"customerId": t.customer_id} if t.customer_id is not None else {}),
    }


@transactions_bp.route("", methods=["GET"])
def list_transactions():
    canceled = request.args.get("canceled")
    filter_val = None
    if canceled is not None:
        filter_val = canceled.lower() == "true"
    return jsonify([_serialize(t) for t in service.list(filter_val)])


@transactions_bp.route("/<int:transaction_id>", methods=["GET"])
def get_transaction(transaction_id):
    try:
        txn = service.get_by_id(transaction_id)
    except LookupError as e:
        return jsonify({"error": str(e)}), 404
    return jsonify(_serialize(txn))


@transactions_bp.route("", methods=["POST"])
def create_transaction():
    data = request.get_json() or {}
    try:
        txn = service.create(data.get("items", []), customer_id=data.get("customerId"))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify(_serialize(txn)), 201


@transactions_bp.route("/<int:transaction_id>/cancellation", methods=["POST"])
def cancel_transaction(transaction_id):
    try:
        txn = service.cancel(transaction_id)
    except LookupError as e:
        return jsonify({"error": str(e)}), 404
    except ConflictError as e:
        return jsonify({"error": str(e)}), 409
    return jsonify(_serialize(txn))
