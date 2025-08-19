import os
from atm import ATM
from flask import Flask, jsonify, request

app = Flask(__name__)
application = app  # important for Elastic Beanstalk

atm = ATM()

def create_sample_accounts():
    """Create sample accounts for testing purposes."""
    if not atm.get_account("12345"):
        atm.add_account("12345", 1000)
    if not atm.get_account("67890"):
        atm.add_account("67890", 500)

# Routes
@app.route("/accounts/<account_number>/balance", methods=["GET"])
def get_balance(account_number):
    account = atm.get_account(account_number)
    if account:
        return jsonify({"account_number": account.number, "balance": account.get_balance()})
    return jsonify({"error": "Account not found"}), 404

@app.route("/accounts/<account_number>/withdraw", methods=["POST"])
def withdraw(account_number):
    account = atm.get_account(account_number)
    if not account:
        return jsonify({"error": "Account not found"}), 404

    data = request.get_json()
    amount = data.get("amount", 0)
    try:
        account.withdraw(amount)
        return jsonify({"account_number": account.number, "balance": account.get_balance()})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@app.route("/accounts/<account_number>/deposit", methods=["POST"])
def deposit(account_number):
    account = atm.get_account(account_number)
    if not account:
        return jsonify({"error": "Account not found"}), 404

    data = request.get_json()
    amount = data.get("amount", 0)
    try:
        account.deposit(amount)
        return jsonify({"account_number": account.number, "balance": account.get_balance()})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@app.route("/accounts", methods=["POST"])
def create_account():
    """
    Create a new account with a starting balance.
    Expected JSON: {"account_id": "99999", "initial_balance": 1000}
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    account_id = data.get("account_id")
    initial_balance = data.get("initial_balance", 0)

    if not account_id:
        return jsonify({"error": "account_id is required"}), 400

    if atm.get_account(account_id):
        return jsonify({"error": "Account already exists"}), 400

    try:
        initial_balance = float(initial_balance)
        if initial_balance < 0:
            return jsonify({"error": "Initial balance cannot be negative"}), 400
    except ValueError:
        return jsonify({"error": "Invalid initial_balance"}), 400

    atm.add_account(account_id, initial_balance)
    return jsonify({"account_id": account_id, "balance": initial_balance}), 201

@app.route("/accounts/<account_id>", methods=["DELETE"])
def delete_account(account_id):
    """
    Delete an existing account by its account_id.
    """
    if not atm.get_account(account_id):
        return jsonify({"error": "Account not found"}), 404

    atm.delete_account(account_id)  # assuming atm object has delete_account method
    return jsonify({"message": f"Account {account_id} deleted"}), 200


@app.route("/health")
def health():
    return "ATM API is running!"



if __name__ == "__main__":
    create_sample_accounts()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)