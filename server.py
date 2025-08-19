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

create_sample_accounts()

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

@app.route("/health")
def health():
    return "ATM API is running!"



if __name__ == "__main__":
    create_sample_accounts()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)