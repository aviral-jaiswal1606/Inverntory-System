import customtkinter as ctk
from tkinter import messagebox, ttk
import config as val

class ManagerView(ctk.CTkFrame):
    def __init__(self, master, inv, auth):
        super().__init__(master, fg_color=val.COLOR_BG)
        self.inv = inv
        self.auth = auth
        
        # Grid Layout
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        
        # 1. Top Bar
        bar = ctk.CTkFrame(self, height=80, fg_color=val.COLOR_Surface, corner_radius=0)
        bar.grid(row=0, column=0, sticky="ew")
        bar.pack_propagate(False)
        
        # Left: Title
        ctk.CTkLabel(bar, text="Inventory Manager", font=val.FONT_HEADER).pack(side="left", padx=30)
        
        # Right: Quick Deposit Tool
        tool_frame = ctk.CTkFrame(bar, fg_color="transparent")
        tool_frame.pack(side="right", padx=30)
        ctk.CTkLabel(tool_frame, text="Quick Deposit | UserID:", text_color=val.COLOR_TEXT_SEC).pack(side="left", padx=5)
        self.en_uid = ctk.CTkEntry(tool_frame, width=60)
        self.en_uid.pack(side="left", padx=5)
        self.en_amt = ctk.CTkEntry(tool_frame, width=80, placeholder_text="$")
        self.en_amt.pack(side="left", padx=5)
        ctk.CTkButton(tool_frame, text="Pay", command=self.do_dep, fg_color=val.COLOR_SUCCESS, width=60).pack(side="left", padx=5)

        # 2. Main Content
        content = ctk.CTkFrame(self, fg_color=val.COLOR_BG)
        content.grid(row=1, column=0, sticky="nsew", padx=30, pady=30)
        
        # Left: Add Item Form
        card_add = ctk.CTkFrame(content, width=300, fg_color=val.COLOR_Surface, corner_radius=15)
        card_add.pack(side="left", fill="y", padx=(0, 20))
        # Prevent shrinking
        card_add.pack_propagate(False)
        
        ctk.CTkLabel(card_add, text="Add New Item", font=val.FONT_SUBHEAD).pack(pady=20)
        
        self.en_n = ctk.CTkEntry(card_add, placeholder_text="Name", width=250)
        self.en_n.pack(pady=10)
        self.en_cat = ctk.CTkEntry(card_add, placeholder_text="Category", width=250)
        self.en_cat.pack(pady=10)
        self.en_q = ctk.CTkEntry(card_add, placeholder_text="Quantity", width=250)
        self.en_q.pack(pady=10)
        self.en_cp = ctk.CTkEntry(card_add, placeholder_text="Cost Price", width=250)
        self.en_cp.pack(pady=10)
        self.en_sp = ctk.CTkEntry(card_add, placeholder_text="Selling Price", width=250)
        self.en_sp.pack(pady=10)
        
        ctk.CTkButton(card_add, text="Save Item", command=self.add, fg_color=val.COLOR_ACCENT, width=250).pack(pady=30)
        
        # Right: Treeview (Logic Fixed)
        list_container = ctk.CTkFrame(content, fg_color=val.COLOR_BG)
        list_container.pack(side="right", fill="both", expand=True)

        cols = ("ID", "Name", "Category", "Qty", "Cost", "Sell")
        self.tree = ttk.Treeview(list_container, columns=cols, show="headings")
        
        for c in cols:
            self.tree.heading(c, text=c)
            if c == "Name": w = 200
            elif c == "Category": w = 150
            else: w = 80
            self.tree.column(c, width=w) 
            
        # Add scrollbar
        sb = ttk.Scrollbar(list_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=sb.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        
        # Delete Button below tree or context menu (keeping simple: selection delete)
        ctk.CTkButton(list_container, text="Delete Selected", command=self.delete_sel, fg_color=val.COLOR_DANGER).pack(side="bottom", pady=10, fill='x')

        self.reload()

    def do_dep(self):
        try:
            self.auth.deposit_funds(int(self.en_uid.get()), float(self.en_amt.get()))
            messagebox.showinfo("Done", "Deposited")
        except: messagebox.showerror("Error", "Check Inputs")

    def reload(self):
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        items = self.inv.get_all_items()
        for i in items:
            # i: id, name, cat, qty, price, cost
            # Tree display order: ID, Name, Cat, Qty, Cost, Sell
            vals = (i[0], i[1], i[2], i[3], f"${i[5]:.2f}", f"${i[4]:.2f}")
            self.tree.insert("", "end", values=vals)

    def add(self):
        try:
            self.inv.add_item(self.en_n.get(), self.en_cat.get(), self.en_q.get(), self.en_cp.get(), self.en_sp.get())
            self.reload()
            messagebox.showinfo("Success", "Item Added")
        except: messagebox.showerror("Error", "Check Inputs")

    def delete_sel(self):
        sel = self.tree.selection()
        if not sel: return
        if messagebox.askyesno("Confirm", "Delete selected items?"):
            for item_id in sel:
                # Get the DB ID (first column)
                db_id = self.tree.item(item_id)['values'][0]
                self.inv.delete_item(db_id)
            self.reload()
