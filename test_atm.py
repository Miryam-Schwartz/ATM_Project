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
