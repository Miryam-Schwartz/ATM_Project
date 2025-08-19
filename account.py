class Account:
    """A class representing a bank account with basic operations
    like deposit, withdraw, and balance inquiry."""
    def __init__(self, number: str, balance:float =0.0):
        self.number = number
        self.balance = balance

    def deposit(self, amount: float):
        if amount <= 0:
            raise ValueError("Invalid amount")
        self.balance += amount

    def withdraw(self, amount: float):
        if amount <= 0:
            raise ValueError("Invalid amount")
        if self.balance < amount:
            raise ValueError("Insufficient funds")
        self.balance -= amount

    def get_balance(self):
        return self.balance