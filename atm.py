from account import Account

class ATM:
    def __init__(self):
        self.accounts = {}

    def add_account(self, account_number: str, balance: float=0.0):
        if account_number in self.accounts:
            raise ValueError("Account already exists")
        self.accounts[account_number] = Account(account_number, balance)

    def get_account(self, account_number: str):
        if account_number not in self.accounts:
            return None
        return self.accounts.get(account_number)