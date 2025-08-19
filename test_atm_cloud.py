import requests
import pytest

BASE_URL = "http://atm-env.eba-kpqvd4n7.us-west-2.elasticbeanstalk.com"
NONEXISTENT_ACCOUNT = "99999"


def create_account(account_id, initial_balance):
    response = requests.post(
        f"{BASE_URL}/accounts",
        json={"account_id": account_id, "balance": initial_balance},
    )
    return response


def delete_account(account_id):
    response = requests.delete(f"{BASE_URL}/accounts/{account_id}")
    return response


# -------------------------
# Fixtures
# -------------------------

@pytest.fixture
def account_12345():
    """Create account 12345 before test, delete after."""
    create_account("12345", 1000)
    yield "12345"
    delete_account("12345")


@pytest.fixture
def account_55555():
    """Create account 55555 before test, delete after."""
    create_account("55555", 300)
    yield "55555"
    delete_account("55555")


# -------------------------
# Balance endpoint tests
# -------------------------

def test_get_balance_existing_account(account_12345):
    response = requests.get(f"{BASE_URL}/accounts/{account_12345}/balance")
    assert response.status_code == 200
    data = response.json()
    assert "balance" in data
    assert data["balance"] == 1000


def test_get_balance_nonexistent_account():
    response = requests.get(f"{BASE_URL}/accounts/{NONEXISTENT_ACCOUNT}/balance")
    assert response.status_code == 404
    data = response.json()
    assert data.get("error") == "Account not found"


# -------------------------
# Deposit endpoint tests
# -------------------------

def test_deposit_existing_account(account_12345):
    response = requests.post(
        f"{BASE_URL}/accounts/{account_12345}/deposit", json={"amount": 500}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["balance"] == 1500


def test_deposit_negative_amount(account_12345):
    response = requests.post(
        f"{BASE_URL}/accounts/{account_12345}/deposit", json={"amount": -100}
    )
    assert response.status_code == 400


def test_deposit_nonexistent_account():
    response = requests.post(
        f"{BASE_URL}/accounts/{NONEXISTENT_ACCOUNT}/deposit", json={"amount": 100}
    )
    assert response.status_code == 404


# -------------------------
# Withdraw endpoint tests
# -------------------------

def test_withdraw_existing_account(account_12345):
    response = requests.post(
        f"{BASE_URL}/accounts/{account_12345}/withdraw", json={"amount": 500}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["balance"] == 500


def test_withdraw_negative_amount(account_12345):
    response = requests.post(
        f"{BASE_URL}/accounts/{account_12345}/withdraw", json={"amount": -100}
    )
    assert response.status_code == 400


def test_withdraw_insufficient_balance(account_12345):
    response = requests.post(
        f"{BASE_URL}/accounts/{account_12345}/withdraw", json={"amount": 1500}
    )
    assert response.status_code == 400


def test_withdraw_nonexistent_account():
    response = requests.post(
        f"{BASE_URL}/accounts/{NONEXISTENT_ACCOUNT}/withdraw", json={"amount": 100}
    )
    assert response.status_code == 404


# -------------------------
# Sequence operations tests
# -------------------------

def test_deposit_then_withdraw(account_12345):
    requests.post(
        f"{BASE_URL}/accounts/{account_12345}/deposit", json={"amount": 200}
    )
    response = requests.post(
        f"{BASE_URL}/accounts/{account_12345}/withdraw", json={"amount": 300}
    )
    data = response.json()
    assert data["balance"] == 900


def test_withdraw_then_deposit(account_12345):
    requests.post(
        f"{BASE_URL}/accounts/{account_12345}/withdraw", json={"amount": 400}
    )
    response = requests.post(
        f"{BASE_URL}/accounts/{account_12345}/deposit", json={"amount": 200}
    )
    data = response.json()
    assert data["balance"] == 800


# -------------------------
# Account management tests
# -------------------------

def test_add_account(account_55555):
    response = requests.get(f"{BASE_URL}/accounts/{account_55555}/balance")
    assert response.status_code == 200
    data = response.json()
    assert data["balance"] == 300


def test_delete_account():
    # Create a temporary account
    temp_account_id = "66666"
    create_account(temp_account_id, 400)

    # Delete the account
    response = delete_account(temp_account_id)
    assert response.status_code == 200

    # Verify deletion
    response = requests.get(f"{BASE_URL}/accounts/{temp_account_id}/balance")
    assert response.status_code == 404
