from flask import Flask

from controllers.customer_controller import customers_bp
from controllers.item_controller import items_bp
from controllers.transaction_controller import transactions_bp

app = Flask(__name__)
app.register_blueprint(items_bp)
app.register_blueprint(customers_bp)
app.register_blueprint(transactions_bp)

if __name__ == "__main__":
    app.run(debug=True)
