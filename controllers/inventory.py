from database import DatabaseManager

class InventoryManager:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def get_all_items(self):
        return self.db.fetch_all("SELECT id, name, category, quantity, price, cost_price FROM inventory")

    def add_item(self, name, category, quantity, cost, price):
        return self.db.execute_commit(
            "INSERT INTO inventory (name, category, quantity, cost_price, price) VALUES (?, ?, ?, ?, ?)",
            (name, category, int(quantity), float(cost), float(price))
        )

    def delete_item(self, item_id):
        return self.db.execute_commit("DELETE FROM inventory WHERE id = ?", (item_id,))
