import customtkinter as ctk
from tkinter import messagebox, ttk
import glob
import os
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import config as val

class AdminView(ctk.CTkFrame):
    def __init__(self, master, db, inv, auth, ords):
        super().__init__(master, fg_color=val.COLOR_BG)
        self.db = db
        self.inv = inv
        self.auth = auth
        self.ords = ords
        
        # Configure Tabs
        self.tab = ctk.CTkTabview(self, fg_color=val.COLOR_BG, text_color=val.COLOR_TEXT, corner_radius=15, width=900, height=600)
        self.tab.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.tab.add("Overview")
        self.tab.add("Users")
        self.tab.add("Analytics")
        self.tab.add("Logs")
        self.tab.add("Coupons")
        
        self.tab._segmented_button.configure(selected_color=val.COLOR_ACCENT, unselected_color=val.COLOR_Surface)

        self.setup_overview(self.tab.tab("Overview"))
        self.setup_users(self.tab.tab("Users"))
        self.setup_analytics(self.tab.tab("Analytics"))
        self.setup_logs(self.tab.tab("Logs"))
        self.setup_coupons(self.tab.tab("Coupons"))

    def setup_overview(self, parent):
        u = self.db.fetch_one("SELECT COUNT(*) FROM users")[0]
        s = self.db.fetch_one("SELECT SUM(total_amount) FROM orders")[0] or 0.0
        
        container = ctk.CTkFrame(parent, fg_color="transparent")
        container.pack(expand=True, fill="both")
        
        ctk.CTkLabel(container, text="System Overview", font=val.FONT_HEADER).pack(pady=30)
        
        grid = ctk.CTkFrame(container, fg_color="transparent")
        grid.pack()
        
        self.card_metric(grid, "Total Users", str(u), 0, 0)
        self.card_metric(grid, "Total Revenue", f"${s:,.2f}", 0, 1)

    def card_metric(self, parent, title, value, r, c):
        card = ctk.CTkFrame(parent, width=250, height=150, fg_color=val.COLOR_Surface, corner_radius=15, border_width=1, border_color=val.COLOR_ACCENT)
        card.grid(row=r, column=c, padx=20, pady=20)
        card.pack_propagate(False)
        ctk.CTkLabel(card, text=title, font=val.FONT_SUBHEAD, text_color=val.COLOR_TEXT_SEC).pack(pady=(30, 10))
        ctk.CTkLabel(card, text=value, font=("Segoe UI", 28, "bold"), text_color=val.COLOR_TEXT).pack()

    def setup_users(self, parent):
        tools = ctk.CTkFrame(parent, fg_color=val.COLOR_Surface, corner_radius=15)
        tools.pack(fill="x", padx=20, pady=20)
        ctk.CTkLabel(tools, text="User Management", font=val.FONT_SUBHEAD).pack(anchor="w", padx=20, pady=10)
        
        all_users = self.db.fetch_all("SELECT id, name, email, role, balance FROM users")
        self.user_map = {f"{u[0]} - {u[1]}": u[0] for u in all_users if u[3] != "Admin"}
        
        ctrl_row = ctk.CTkFrame(tools, fg_color="transparent")
        ctrl_row.pack(fill="x", padx=20, pady=(0, 20))
        
        self.cb_user = ctk.CTkComboBox(ctrl_row, values=list(self.user_map.keys()), width=250)
        self.cb_user.pack(side="left", padx=5)
        
        self.cb_role = ctk.CTkComboBox(ctrl_row, values=["Customer", "Manager"], width=120)
        self.cb_role.pack(side="left", padx=5)
        ctk.CTkButton(ctrl_row, text="Update Role", command=self.do_role, fg_color=val.COLOR_ACCENT).pack(side="left", padx=5)
        
        ctk.CTkLabel(ctrl_row, text="| Add Funds:", text_color=val.COLOR_TEXT_SEC).pack(side="left", padx=10)
        self.en_fund = ctk.CTkEntry(ctrl_row, width=100, placeholder_text="0.00")
        self.en_fund.pack(side="left", padx=5)
        ctk.CTkButton(ctrl_row, text="Deposit", command=self.do_deposit, fg_color=val.COLOR_SUCCESS).pack(side="left", padx=5)
        
        list_container = ctk.CTkFrame(parent, fg_color=val.COLOR_BG)
        list_container.pack(fill="both", expand=True, padx=20, pady=10)
        
        cols = ("ID", "Name", "Email", "Role", "Balance")
        self.tree = ttk.Treeview(list_container, columns=cols, show="headings", height=15)
        
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
            
        self.tree.pack(fill="both", expand=True)
        for u in all_users:
            self.tree.insert("", "end", values=(u[0], u[1], u[2], u[3], f"${u[4]:.2f}"))

    def do_role(self):
        sel = self.cb_user.get()
        if sel in self.user_map:
            uid = self.user_map[sel]
            self.db.execute_commit("UPDATE users SET role = ? WHERE id = ?", (self.cb_role.get(), uid))
            messagebox.showinfo("Success", "Role Updated! Please restart/refresh if needed.")

    def do_deposit(self):
        sel = self.cb_user.get()
        if sel in self.user_map:
            try:
                amt = float(self.en_fund.get())
                self.auth.deposit_funds(self.user_map[sel], amt)
                messagebox.showinfo("Success", f"Deposited ${amt}")
            except: messagebox.showerror("Error", "Invalid Amount")

    def setup_analytics(self, parent):
        cats = {}
        cost_val, sell_val = 0, 0
        for i in self.inv.get_all_items():
            cats[i[2]] = cats.get(i[2], 0) + i[3]
            cost_val += i[5] * i[3]
            sell_val += i[4] * i[3]

        cont = ctk.CTkFrame(parent, fg_color="transparent")
        cont.pack(fill='both', expand=True, padx=20, pady=20)
        
        fig = Figure(figsize=(10, 5), dpi=100)
        fig.patch.set_facecolor(val.COLOR_BG)
        
        ax1 = fig.add_subplot(121)
        ax1.set_facecolor(val.COLOR_BG)
        ax1.set_title("Stock Distribution", color='white')
        if cats:
            wedges, texts, autotexts = ax1.pie(list(cats.values()), labels=list(cats.keys()), autopct='%1.1f%%', 
                                               colors=['#6C63FF', '#2ED573', '#FF4757', '#FFA502'], textprops={'color':"white"})
            for t in autotexts: t.set_color('black')

        ax2 = fig.add_subplot(122)
        ax2.set_facecolor(val.COLOR_BG)
        ax2.set_title("Valuation ($)", color='white')
        
        labels = ["Cost", "Revenue"]
        vals = [cost_val, sell_val]
        ax2.bar(labels, vals, color=['#FF4757', '#2ED573'])
        ax2.tick_params(axis='x', colors='white')
        ax2.tick_params(axis='y', colors='white')
        for spine in ax2.spines.values(): spine.set_edgecolor('white')

        cv = FigureCanvasTkAgg(fig, cont)
        cv.draw()
        cv.get_tk_widget().pack(fill="both", expand=True)

    def setup_logs(self, parent):
        cont = ctk.CTkFrame(parent, fg_color="transparent")
        cont.pack(fill="both", expand=True, padx=20, pady=20)
        
        list_f = ctk.CTkScrollableFrame(cont, width=300, label_text="Receipt Files", fg_color=val.COLOR_Surface)
        list_f.pack(side="left", fill="y", padx=(0, 20))
        
        txt = ctk.CTkTextbox(cont, fg_color=val.COLOR_Surface, text_color=val.COLOR_TEXT, font=("Consolas", 12))
        txt.pack(side="right", fill="both", expand=True)

        try:
            # FIX: Ensure we are globs absolute path
            ptrn = os.path.join(val.RECEIPTS_DIR, "*.txt")
            files = glob.glob(ptrn)
            for f in files:
                name = os.path.basename(f)
                ctk.CTkButton(list_f, text=name, fg_color=val.COLOR_BG, hover_color=val.COLOR_ACCENT,
                              command=lambda p=f: self.read(p, txt)).pack(fill="x", pady=2)
        except Exception as e:
            ctk.CTkLabel(list_f, text=str(e)).pack()

    def read(self, p, w):
        w.delete("0.0", "end")
        try:
            with open(p, "r") as f: w.insert("0.0", f.read())
        except: w.insert("0.0", "Error reading file.")

    def setup_coupons(self, parent):
        # Tools
        tools = ctk.CTkFrame(parent, fg_color=val.COLOR_Surface, corner_radius=15)
        tools.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(tools, text="New Coupon", font=val.FONT_SUBHEAD).pack(side="left", padx=20)
        self.en_c = ctk.CTkEntry(tools, placeholder_text="Code (e.g. SAVE20)", width=150)
        self.en_c.pack(side="left", padx=10)
        self.en_p = ctk.CTkEntry(tools, placeholder_text="%", width=60)
        self.en_p.pack(side="left", padx=10)
        ctk.CTkButton(tools, text="Create", command=self.do_coup, fg_color=val.COLOR_ACCENT).pack(side="left", padx=20)

        # List
        ctk.CTkLabel(parent, text="Active Coupons", font=val.FONT_SUBHEAD).pack(pady=(10, 5))
        self.coup_list = ctk.CTkScrollableFrame(parent, fg_color=val.COLOR_BG)
        self.coup_list.pack(fill="both", expand=True, padx=20, pady=10)
        self.reload_coupons()

    def reload_coupons(self):
        for w in self.coup_list.winfo_children(): w.destroy()
        coups = self.ords.get_all_coupons()
        for c in coups:
            # c: code, percent
            frame = ctk.CTkFrame(self.coup_list, fg_color=val.COLOR_Surface)
            frame.pack(fill="x", pady=5)
            
            ctk.CTkLabel(frame, text=f"CODE: {c[0]}", font=("Segoe UI", 12, "bold")).pack(side="left", padx=20)
            ctk.CTkLabel(frame, text=f"DISCOUNT: {c[1]}%", text_color=val.COLOR_ACCENT).pack(side="left", padx=20)
            
            ctk.CTkButton(frame, text="Delete", width=60, fg_color=val.COLOR_DANGER, 
                          command=lambda x=c[0]: self.del_coup(x)).pack(side="right", padx=10, pady=10)

    def do_coup(self):
        c, p = self.en_c.get(), self.en_p.get()
        if c and p:
            self.ords.create_coupon(c, p)
            self.reload_coupons()
            messagebox.showinfo("Done", "Coupon Created")

    def del_coup(self, code):
        if messagebox.askyesno("Confirm", "Delete Coupon?"):
            self.ords.delete_coupon(code)
            self.reload_coupons()
