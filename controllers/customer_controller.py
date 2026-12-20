import os

from flask import Blueprint, jsonify, request

from models.customer_dao import CustomerDAO
from services.customer_service import CustomerService

customers_bp = Blueprint("customers", __name__, url_prefix="/customers")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
service = CustomerService(CustomerDAO(os.path.join(BASE_DIR, "shop.db")))


@customers_bp.post("")
def create_customer():
    data = request.get_json() or {}
    try:
        customer = service.create(
            name=data.get("name", ""),
            email=data.get("email", ""),
            phoneNumber=data.get("phoneNumber", ""),
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify(customer.__dict__), 201


@customers_bp.get("")
def list_customers():
    return jsonify([i.__dict__ for i in service.get_all()])


@customers_bp.get("/<int:customer_id>")
def get_customer(customer_id):
    try:
        customer = service.get_by_id(customer_id)
    except LookupError as e:
        return jsonify({"error": str(e)}), 404
    return jsonify(customer.__dict__)


@customers_bp.put("/<int:customer_id>")
def update_customer(customer_id):
    data = request.get_json() or {}
    try:
        customer = service.update(
            customer_id=customer_id,
            name=data.get("name", ""),
            email=data.get("email", ""),
            phoneNumber=data.get("phoneNumber", ""),
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except LookupError as e:
        return jsonify({"error": str(e)}), 404
    return jsonify(customer.__dict__)
