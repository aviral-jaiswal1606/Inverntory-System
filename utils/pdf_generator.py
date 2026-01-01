import os
from datetime import datetime
from config import RECEIPTS_DIR

def generate_receipt_text(order_id, user_id, user_name, items, raw_total, discount_amount, final_total, date_str):
    """
    Generates a receipt text file in the receipts directory.
    Filename Pattern: {user_id}_{timestamp}.txt (as per requirements)
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{user_id}_{timestamp}.txt"
    path = os.path.join(RECEIPTS_DIR, filename)
    
    try:
        with open(path, "w") as f:
            f.write("=== RECEIPT ===\n")
            f.write(f"Order ID: {order_id}\n")
            f.write(f"Customer: {user_name} (ID: {user_id})\n")
            f.write(f"Date: {date_str}\n")
            f.write("-" * 30 + "\n")
            for i in items:
                # Expecting item dict with 'name', 'quantity', 'price'
                f.write(f"{i['name']} x{i['quantity']} (${i['price']:.2f})\n")
            f.write("-" * 30 + "\n")
            f.write(f"Subtotal: ${raw_total:.2f}\n")
            f.write(f"Discount: -${discount_amount:.2f}\n")
            f.write(f"TOTAL:    ${final_total:.2f}\n")
            f.write("===============\n")
        return True, path
    except Exception as e:
        return False, str(e)
