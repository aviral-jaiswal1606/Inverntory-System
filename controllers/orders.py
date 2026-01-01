import json
from datetime import datetime
from database import DatabaseManager
from utils.pdf_generator import generate_receipt_text

class OrderManager:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def check_coupon(self, code):
        row = self.db.fetch_one("SELECT discount_percent FROM coupons WHERE code = ?", (code,))
        if row: return int(row[0])
        return 0

    def get_all_coupons(self):
        return self.db.fetch_all("SELECT code, discount_percent FROM coupons")

    def create_coupon(self, code, percent):
        return self.db.execute_commit("INSERT INTO coupons (code, discount_percent) VALUES (?, ?)", (code, int(percent)))

    def delete_coupon(self, code):
        return self.db.execute_commit("DELETE FROM coupons WHERE code = ?", (code,))

    def process_order(self, user_id, user_name, cart_items, discount_pct=0):
        raw_total = sum(item['price'] * item['quantity'] for item in cart_items)
        discount_amount = raw_total * (discount_pct / 100)
        final_total = raw_total - discount_amount
        
        user = self.db.fetch_one("SELECT balance FROM users WHERE id = ?", (user_id,))
        if not user or user[0] < final_total:
            return False, f"Insufficient funds. Need ${final_total:.2f}"
        
        # Determine connection logic - we need transaction support
        # Since DatabaseManager uses context managers for single queries, we'll need to handle transaction manually here
        # or rely on individual queries if strictly following pattern.
        # Ideally, DatabaseManager should expose a connection for transactions.
        # For this refactor, I will access _get_connection provided by db manager if needed, 
        # but to keep it clean, I'll extend db manager or just do it raw here using db's logic.
        
        # NOTE: Using _get_connection directly to ensure atomic transaction
        conn = self.db._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE users SET balance = balance - ? WHERE id = ?", (final_total, user_id))
            for item in cart_items:
                cursor.execute("UPDATE inventory SET quantity = quantity - ? WHERE id = ?", (item['quantity'], item['id']))
            
            items_json = json.dumps(cart_items)
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("INSERT INTO orders (user_id, items_details, total_amount, order_date) VALUES (?, ?, ?, ?)",
                           (user_id, items_json, final_total, now))
            order_id = cursor.lastrowid
            conn.commit()
            
            generate_receipt_text(order_id, user_id, user_name, cart_items, raw_total, discount_amount, final_total, now)
            return True, f"Order #{order_id} Successful!"
        except Exception as e:
            conn.rollback()
            return False, str(e)
        finally:
            conn.close()
