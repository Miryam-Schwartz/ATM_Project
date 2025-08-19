import pytest
from server import app, atm

@pytest.fixture(autouse=True)
def setup_accounts():
    # Clear accounts before each test
    atm.accounts.clear()

    # Add test accounts
    atm.add_account("11111", 200)
    atm.add_account("22222", 500)

    yield  # tests run here

    # Clear accounts after each test
    atm.accounts.clear()


@pytest.fixture
def client():
    return app.test_client()


# -------------------------
# Balance checks
# -------------------------
def test_get_balance_existing_account(client):
    resp = client.get("/accounts/11111/balance")
    assert resp.status_code == 200
    assert resp.json["balance"] == 200

def test_get_balance_nonexistent_account(client):
    resp = client.get("/accounts/99999/balance")
    assert resp.status_code == 404
    assert "error" in resp.json


# -------------------------
# Withdraw tests
# -------------------------
def test_withdraw_success(client):
    resp = client.post("/accounts/11111/withdraw", json={"amount": 50})
    assert resp.status_code == 200
    assert resp.json["balance"] == 150

def test_withdraw_insufficient_funds(client):
    resp = client.post("/accounts/11111/withdraw", json={"amount": 500})
    assert resp.status_code == 400
    assert "error" in resp.json

def test_withdraw_nonexistent_account(client):
    resp = client.post("/accounts/99999/withdraw", json={"amount": 50})
    assert resp.status_code == 404
    assert "error" in resp.json

def test_withdraw_zero_amount(client):
    resp = client.post("/accounts/11111/withdraw", json={"amount": 0})
    assert resp.status_code == 400 or resp.status_code == 200  # depends on ATM.withdraw implementation
    # You can assert error message if ATM raises


# -------------------------
# Deposit tests
# -------------------------
def test_deposit_success(client):
    resp = client.post("/accounts/11111/deposit", json={"amount": 100})
    assert resp.status_code == 200
    assert resp.json["balance"] == 300

def test_deposit_negative_amount(client):
    resp = client.post("/accounts/11111/deposit", json={"amount": -50})
    assert resp.status_code == 400
    assert "error" in resp.json

def test_deposit_nonexistent_account(client):
    resp = client.post("/accounts/99999/deposit", json={"amount": 50})
    assert resp.status_code == 404
    assert "error" in resp.json

def test_deposit_zero_amount(client):
    resp = client.post("/accounts/11111/deposit", json={"amount": 0})
    assert resp.status_code == 400 or resp.status_code == 200  # depends on ATM.deposit implementation

# -------------------------
# Account creation tests
# -------------------------
def test_create_account_success(client):
    # Create a new account
    resp = client.post("/accounts", json={"account_id": "33333", "balance": 400})
    assert resp.status_code == 201
    assert resp.json["account_id"] == "33333"
    assert resp.json["balance"] == 400
    # Cleanup
    client.delete("/accounts/33333")


def test_create_account_existing_id(client):
    # Try to create an account that already exists
    resp = client.post("/accounts", json={"account_id": "11111", "balance": 100})
    assert resp.status_code == 400
    assert "error" in resp.json


def test_create_account_missing_account_id(client):
    # Missing account_id in request
    resp = client.post("/accounts", json={"balance": 100})
    assert resp.status_code == 400
    assert "error" in resp.json


def test_create_account_negative_balance(client):
    # Initial balance is negative
    resp = client.post("/accounts", json={"account_id": "44444", "balance": -50})
    assert resp.status_code == 400
    assert "error" in resp.json


def test_create_account_invalid_balance(client):
    # Initial balance is not a number
    resp = client.post("/accounts", json={"account_id": "55555", "balance": "abc"})
    assert resp.status_code == 400
    assert "error" in resp.json


# -------------------------
# Account deletion tests
# -------------------------
def test_delete_account_success(client):
    # First, create account to delete
    client.post("/accounts", json={"account_id": "66666", "balance": 100})
    # Delete the account
    resp = client.delete("/accounts/66666")
    assert resp.status_code == 200
    assert "message" in resp.json
    # Verify account no longer exists
    resp_check = client.get("/accounts/66666/balance")
    assert resp_check.status_code == 404


def test_delete_account_nonexistent(client):
    # Try to delete an account that doesn't exist
    resp = client.delete("/accounts/99999")
    assert resp.status_code == 404
    assert "error" in resp.json

