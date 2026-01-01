import customtkinter as ctk
import config as val
from views.login_view import LoginView
from views.admin_view import AdminView
from views.manager_view import ManagerView
from views.customer_view import CustomerView
from views.settings_view import SettingsView

class MainWindow(ctk.CTk):
    def __init__(self, db, auth, inv, ords):
        super().__init__()
        self.db, self.auth, self.inv, self.ords = db, auth, inv, ords
        self.geometry("1200x800")
        self.title(val.APP_NAME)
        self.configure(fg_color=val.COLOR_BG)
        
        self.container = ctk.CTkFrame(self, fg_color=val.COLOR_BG)
        self.container.pack(fill="both", expand=True)
        
        self.show_login()

    def clear(self):
        for w in self.container.winfo_children(): w.destroy()

    def show_login(self):
        self.clear()
        LoginView(self.container, self.auth, self.on_login_success, self.show_register, is_register=False)

    def show_register(self):
        self.clear()
        LoginView(self.container, self.auth, self.on_login_success, self.show_login, is_register=True)

    def on_login_success(self):
        self.clear()
        self.container.grid_columnconfigure(1, weight=1)
        self.container.grid_rowconfigure(0, weight=1)
        
        role = self.auth.current_user['role']
        
        # Sidebar
        sb = ctk.CTkFrame(self.container, width=200, corner_radius=0, fg_color=val.COLOR_Surface)
        sb.grid(row=0, column=0, sticky="nsew")
        sb.pack_propagate(False)
        
        ctk.CTkLabel(sb, text="STORE", font=("Segoe UI", 30, "bold"), text_color=val.COLOR_ACCENT).pack(pady=(40, 10))
        ctk.CTkLabel(sb, text=role.upper(), font=("Segoe UI", 12), text_color=val.COLOR_TEXT_SEC).pack(pady=(0, 40))
        
        # Determine Main View Class
        if role == "Admin": 
            self.view_dashboard = AdminView
            self.args_dashboard = (self.db, self.inv, self.auth, self.ords)
        elif role == "Manager":
            self.view_dashboard = ManagerView
            self.args_dashboard = (self.inv, self.auth)
        else:
            self.view_dashboard = CustomerView
            self.args_dashboard = (self.inv, self.ords, self.auth)
            
        # Navigation
        self.btn_dash = self.nav_btn(sb, "Dashboard", True, self.go_dashboard)
        self.btn_sets = self.nav_btn(sb, "Settings", False, self.go_settings)
        
        ctk.CTkButton(sb, text="Logout", command=self.logout, fg_color=val.COLOR_DANGER, 
                      hover_color="#ff6b81", height=40, width=160).pack(side="bottom", pady=40)
        
        # Content Area
        self.content_area = ctk.CTkFrame(self.container, fg_color=val.COLOR_BG)
        self.content_area.grid(row=0, column=1, sticky="nsew")
        
        self.go_dashboard()

    def nav_btn(self, parent, text, active, cmd):
        fg = val.COLOR_ACCENT if active else "transparent"
        btn = ctk.CTkButton(parent, text=text, fg_color=fg, width=160, height=40, font=val.FONT_SIDEBAR, 
                            anchor="w", hover_color=val.COLOR_ACCENT, command=cmd)
        btn.pack(pady=5)
        return btn

    def set_active(self, btn):
        self.btn_dash.configure(fg_color="transparent")
        self.btn_sets.configure(fg_color="transparent")
        btn.configure(fg_color=val.COLOR_ACCENT)

    def go_dashboard(self):
        self.set_active(self.btn_dash)
        for w in self.content_area.winfo_children(): w.destroy()
        self.view_dashboard(self.content_area, *self.args_dashboard).pack(fill="both", expand=True)

    def go_settings(self):
        self.set_active(self.btn_sets)
        for w in self.content_area.winfo_children(): w.destroy()
        SettingsView(self.content_area, self.auth).pack(fill="both", expand=True)

    def logout(self):
        self.auth.logout()
        self.container.pack_forget()
        self.container = ctk.CTkFrame(self, fg_color=val.COLOR_BG)
        self.container.pack(fill="both", expand=True)
        self.show_login()
