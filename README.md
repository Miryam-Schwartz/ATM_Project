# ATM API Project

This project is a simple ATM system implemented in Python and exposed as a RESTful API using Flask. The API is deployed on AWS Elastic Beanstalk.

---

## Design Overview

The project is structured into two main components:

1. **ATM System (Backend Logic)**  
   - `Account` class: Represents a bank account with basic operations such as `deposit`, `withdraw`, and `get_balance`.  
   - `ATM` class: Manages multiple accounts, allowing addition and deletion, and retrieval of accounts.

2. **Flask API (Web Interface)**  
   - Exposes endpoints for interacting with the ATM system remotely:  
     - `GET /accounts/<account_number>/balance` – retrieve balance  
     - `POST /accounts/<account_number>/deposit` – deposit money  
     - `POST /accounts/<account_number>/withdraw` – withdraw money  
     - `POST /accounts` – create a new account  
     - `DELETE /accounts/<account_id>` – delete an account  
     - `GET /health` – check if API is running  

The design separates business logic from web logic, making the core ATM functionality reusable independently from Flask.

---

## Approach and Challenges

**Approach:**  
- I designed the project with simplicity and modularity in mind. The `ATM` class acts as a controller for `Account` instances, ensuring that all account operations are centralized.  
- Flask routes handle HTTP requests, parse JSON data, validate input, and call the appropriate ATM methods.  
- When the server runs in the cloud, initially there are no accounts, so the first account must be added manually.

**Challenges Faced:**  
- **Input Validation:** Ensuring that all API requests handle invalid inputs gracefully (negative amounts, non-existent accounts, duplicate accounts).  
- **Separation of Concerns:** Keeping the ATM logic independent of Flask, which allows for easier unit testing and future expansion.  
- **Deployment to AWS Elastic Beanstalk:** Configuring Flask for production deployment required understanding environment variables, port management, and ensuring the app object is correctly exposed for EB.

---

## Accessing the API

To interact with the ATM server running in the cloud, use the following URL:

[http://atm-env.eba-kpqvd4n7.us-west-2.elasticbeanstalk.com/](http://atm-env.eba-kpqvd4n7.us-west-2.elasticbeanstalk.com/)

You can send HTTP requests to this server to create accounts, deposit, withdraw, or check balances.

### Example API Calls

**Get balance**
```bash
GET /accounts/12345/balance
```

**Deposit money**
```bash
POST /accounts/12345/deposit
Content-Type: application/json
{
    "amount": 200
}
```

**Withdraw money**
```bash
POST /accounts/12345/withdraw
Content-Type: application/json
{
    "amount": 150
}
```

**Create account**
```bash
POST /accounts
Content-Type: application/json
{
    "account_id": "99999",
    "balance": 1000
}
```

**Delete account**
```bash
DELETE /accounts/99999
```

---

## Deployment

The API is deployed on AWS Elastic Beanstalk. The Flask app is configured to use the environment `PORT` variable and the `application` object for EB compatibility.

---

## GitHub Repository

You can find the full code here:  
[https://github.com/Miryam-Schwartz/ATM_Project](https://github.com/Miryam-Schwartz/ATM_Project)

---

## Notes

- The system currently stores accounts in memory. For a production-ready version, a database would be needed.
- Input validation is included, but additional security measures (authentication, HTTPS) are recommended for real-world use.

## Testing

This project includes two types of tests to ensure the ATM API works correctly:

### 1. Local Logic Tests
- Implemented using `pytest` and Flask's test client.
- These tests run **locally**, without the cloud server, to verify the ATM logic and API endpoints before deployment.
- Example tests:
  - Checking account balances (`GET /accounts/<account_number>/balance`)
  - Deposits and withdrawals with valid and invalid amounts
  - Creating accounts with valid, invalid, or duplicate IDs
  - Deleting existing and non-existent accounts
- A fixture automatically sets up test accounts (`11111` with balance 200 and `22222` with balance 500) before each test and clears them afterwards to ensure isolation.

### 2. Remote Server Tests
- Implemented using `pytest` and `requests`.
- These tests interact with the **cloud server** at:
http://atm-env.eba-kpqvd4n7.us-west-2.elasticbeanstalk.com/

- Purpose:
  - Verify that the deployed server correctly handles requests.
  - Check real HTTP responses for endpoints: balance, deposit, withdraw, account creation, and deletion.
  - Fixtures create temporary accounts before the test and remove them afterwards to keep the cloud server state clean.
- Tests include:
  - Depositing and withdrawing funds, including edge cases like negative amounts or insufficient funds
  - Sequence operations (deposit then withdraw, withdraw then deposit)
  - Account management (adding and deleting accounts)
  - Handling non-existent accounts correctly

**Summary:**  
By combining local logic tests and remote server tests, the project ensures that the core ATM functionality is correct and that the deployed API behaves as expected in the cloud environment.