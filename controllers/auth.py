from datetime import datetime
from database import DatabaseManager

class AuthManager:
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.current_user = None

    def login(self, email, password):
        user = self.db.fetch_one(
            "SELECT * FROM users WHERE email = ? AND password = ?", 
            (email, password)
        )
        if user:
            self.current_user = {
                "id": user[0], "name": user[1], "email": user[2],
                "role": user[4], "balance": user[5]
            }
            return True, "Login Successful"
        return False, "Invalid Credentials"

    def register(self, name, email, password, role="Customer"):
        init_bal = 10000.0 if role == "Customer" else 0.0
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        success, msg = self.db.execute_commit(
            "INSERT INTO users (name, email, password, role, balance, registration_date) VALUES (?, ?, ?, ?, ?, ?)",
            (name, email, password, role, init_bal, now)
        )
        if success and role == "Customer":
             return True, "Registration Successful! $10,000 Bonus Added."
        return success, msg

    def logout(self):
        self.current_user = None
    
    def refresh_user_data(self):
        if self.current_user:
            u = self.db.fetch_one("SELECT balance, name, email, password FROM users WHERE id = ?", (self.current_user["id"],))
            if u: 
                self.current_user["balance"] = u[0]
                self.current_user["name"] = u[1]
                self.current_user["email"] = u[2]
                # we don't store password in current_user for safety usually, but if needed for UI prefill:
                # self.current_user["password"] = u[3]

    def deposit_funds(self, user_id, amount):
        return self.db.execute_commit("UPDATE users SET balance = balance + ? WHERE id = ?", (amount, user_id))

    def update_profile(self, user_id, new_name, new_pass):
        success, msg = self.db.execute_commit("UPDATE users SET name = ?, password = ? WHERE id = ?", (new_name, new_pass, user_id))
        if success:
            if self.current_user and self.current_user["id"] == user_id:
                self.current_user["name"] = new_name
        return success, msg
