import customtkinter as ctk
from tkinter import messagebox
import glob
import os
import config as val

class CustomerView(ctk.CTkFrame):
    def __init__(self, master, inv, ords, auth):
        super().__init__(master, fg_color=val.COLOR_BG)
        self.inv = inv
        self.ords = ords
        self.auth = auth
        self.cart = []
        self.discount_pct = 0
        
        self.tab = ctk.CTkTabview(self, fg_color=val.COLOR_BG, text_color=val.COLOR_TEXT, corner_radius=15)
        self.tab.pack(fill="both", expand=True, padx=20, pady=10)
        self.tab._segmented_button.configure(selected_color=val.COLOR_ACCENT, unselected_color=val.COLOR_Surface)
        
        self.setup_shop(self.tab.add("Marketplace"))
        self.setup_history(self.tab.add("My Orders"))

    def setup_shop(self, parent):
        h_frame = ctk.CTkFrame(parent, fg_color="transparent", height=50)
        h_frame.pack(fill="x", pady=10)
        self.lbl_bal = ctk.CTkLabel(h_frame, text="Loading...", font=val.FONT_SUBHEAD, text_color=val.COLOR_ACCENT)
        self.lbl_bal.pack(side="right", padx=20)
        
        content = ctk.CTkFrame(parent, fg_color="transparent")
        content.pack(fill="both", expand=True)
        
        self.fr_items = ctk.CTkScrollableFrame(content, fg_color=val.COLOR_BG, label_text="Available Items")
        self.fr_items.pack(side="left", fill="both", expand=True, padx=(0, 20))
        
        self.fr_cart = ctk.CTkFrame(content, width=320, fg_color=val.COLOR_Surface, corner_radius=15)
        self.fr_cart.pack(side="right", fill="y", padx=0)
        self.fr_cart.pack_propagate(False)
        
        ctk.CTkLabel(self.fr_cart, text="Your Cart", font=val.FONT_SUBHEAD).pack(pady=20)
        
        self.cart_list = ctk.CTkScrollableFrame(self.fr_cart, fg_color="transparent", height=300)
        self.cart_list.pack(fill="x", padx=10)
        
        c_frame = ctk.CTkFrame(self.fr_cart, fg_color=val.COLOR_BG, corner_radius=10)
        c_frame.pack(pady=10, padx=10, fill="x")
        self.en_coup = ctk.CTkEntry(c_frame, placeholder_text="Coupon Code", width=150)
        self.en_coup.pack(side="left", padx=10, pady=10)
        ctk.CTkButton(c_frame, text="Apply", width=60, command=self.apply_coup, fg_color=val.COLOR_ACCENT).pack(side="right", padx=10)
        
        self.btn_buy = ctk.CTkButton(self.fr_cart, text="Checkout", command=self.buy, state="disabled", fg_color=val.COLOR_SUCCESS, height=50)
        self.btn_buy.pack(side="bottom", pady=20, padx=20, fill="x")
        
        self.reload_shop()

    def apply_coup(self):
        val_pct = self.ords.check_coupon(self.en_coup.get())
        if val_pct > 0:
            self.discount_pct = val_pct
            messagebox.showinfo("Applied", f"{val_pct}% Off")
            self.reload_cart()
        else:
            messagebox.showerror("Error", "Invalid Code")

    def reload_shop(self):
        self.auth.refresh_user_data()
        bal = self.auth.current_user.get('balance', 0.0)
        self.lbl_bal.configure(text=f"Wallet: ${bal:,.2f}")
        
        for w in self.fr_items.winfo_children(): w.destroy()
        
        row, col = 0, 0
        items = self.inv.get_all_items()
        
        for i in items:
            # i: id, name, cat, qty, price, cost
            if i[3] > 0:
                self.create_item_card(i, row, col)
                col += 1
                if col > 2:
                    col = 0
                    row += 1

    def create_item_card(self, item, r, c):
        card = ctk.CTkFrame(self.fr_items, width=200, height=180, fg_color=val.COLOR_Surface, corner_radius=15, border_width=1, border_color="#333")
        card.grid(row=r, column=c, padx=10, pady=10)
        card.pack_propagate(False)
        
        ctk.CTkLabel(card, text=item[1], font=("Segoe UI", 16, "bold"), wraplength=180).pack(pady=(15, 5))
        ctk.CTkLabel(card, text=f"${item[4]:.2f}", text_color=val.COLOR_ACCENT).pack()
        ctk.CTkLabel(card, text=f"{item[3]} Left", text_color="gray", font=("Segoe UI", 10)).pack()
        
        ctk.CTkButton(card, text="Add", width=100, height=30, fg_color=val.COLOR_BG, hover_color=val.COLOR_ACCENT,
                      command=lambda x=item: self.add(x)).pack(side="bottom", pady=15)

    def add(self, i):
        # i: id, name, cat, qty, price, cost
        # Check stock constraint
        current_in_cart = sum(c['quantity'] for c in self.cart if c['id'] == i[0])
        if current_in_cart >= i[3]:
            messagebox.showwarning("Stock", "Max quantity reached")
            return

        # Consolidate
        found = False
        for c in self.cart:
            if c['id'] == i[0]:
                c['quantity'] += 1
                found = True
                break
        
        if not found:
            # Store max quantity (i[3]) for future validations
            self.cart.append({'id':i[0], 'name':i[1], 'price':i[4], 'quantity':1, 'max': i[3]})
            
        self.reload_cart()

    def reload_cart(self):
        for w in self.cart_list.winfo_children(): w.destroy()
        sub = sum(x['price']*x['quantity'] for x in self.cart)
        final = sub - (sub * (self.discount_pct/100))
        
        self.btn_buy.configure(state="normal" if sub>0 else "disabled", text=f"Pay ${final:.2f}")
        
        for idx, c in enumerate(self.cart):
            f = ctk.CTkFrame(self.cart_list, fg_color=val.COLOR_BG, height=50) # Taller for buttons
            f.pack(fill="x", pady=2)
            
            # Info
            info = ctk.CTkFrame(f, fg_color="transparent")
            info.pack(side="left", padx=5)
            ctk.CTkLabel(info, text=c['name'], font=("Segoe UI", 12, "bold"), anchor="w", width=100).pack(anchor="w")
            ctk.CTkLabel(info, text=f"${c['price']*c['quantity']:.2f}", text_color="gray", font=("Segoe UI", 10), anchor="w").pack(anchor="w")

            # Controls
            ctrl = ctk.CTkFrame(f, fg_color="transparent")
            ctrl.pack(side="right", padx=5)
            
            ctk.CTkButton(ctrl, text="-", width=25, height=25, fg_color=val.COLOR_Surface, 
                          command=lambda x=idx: self.change_qty(x, -1)).pack(side="left", padx=2)
            
            ctk.CTkLabel(ctrl, text=str(c['quantity']), width=20).pack(side="left", padx=2)
            
            ctk.CTkButton(ctrl, text="+", width=25, height=25, fg_color=val.COLOR_Surface, 
                          command=lambda x=idx: self.change_qty(x, 1)).pack(side="left", padx=2)
            
            ctk.CTkButton(ctrl, text="x", width=25, height=25, fg_color=val.COLOR_DANGER, 
                          command=lambda x=idx: self.rem(x)).pack(side="left", padx=(5, 0))

    def change_qty(self, idx, delta):
        item = self.cart[idx]
        new_q = item['quantity'] + delta
        if new_q < 1:
            return # Use remove button to delete
        
        if new_q > item['max']:
             messagebox.showwarning("Limit", f"Only {item['max']} available.")
             return
             
        item['quantity'] = new_q
        self.reload_cart()

    def rem(self, i): del self.cart[i]; self.reload_cart()

    def buy(self):
        u = self.auth.current_user
        ok, msg = self.ords.process_order(u['id'], u['name'], self.cart, self.discount_pct)
        messagebox.showinfo("Result", msg)
        if ok:
            self.cart = []
            self.discount_pct = 0
            self.reload_shop() # Refreshes wallet/stock
            self.reload_cart() # Clear UI
            self.refresh_hist()

    def setup_history(self, parent):
        cont = ctk.CTkFrame(parent, fg_color=val.COLOR_BG)
        cont.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.hist_list = ctk.CTkScrollableFrame(cont, width=250, label_text="Past Receipts")
        self.hist_list.pack(side="left", fill="y", padx=(0, 20))
        
        self.hist_txt = ctk.CTkTextbox(cont, fg_color=val.COLOR_Surface, font=("Consolas", 12))
        self.hist_txt.pack(side="right", fill="both", expand=True)
        self.refresh_hist()

    def refresh_hist(self):
        for w in self.hist_list.winfo_children(): w.destroy()
        uid = self.auth.current_user['id']
        files = glob.glob(os.path.join(val.RECEIPTS_DIR, f"{uid}_*.txt"))
        for f in files:
            ctk.CTkButton(self.hist_list, text=os.path.basename(f), fg_color=val.COLOR_Surface,
                          command=lambda x=f: self.read(x)).pack(fill="x", pady=2)
            
    def read(self, p):
        self.hist_txt.delete("0.0", "end")
        try:
            with open(p, "r") as f: self.hist_txt.insert("0.0", f.read())
        except: pass
