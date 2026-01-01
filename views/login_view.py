import customtkinter as ctk
from tkinter import messagebox
import config as val

class LoginView(ctk.CTkFrame):
    def __init__(self, master, auth_controller, on_login_success, on_show_register=None, is_register=False):
        super().__init__(master, fg_color=val.COLOR_BG)
        self.auth = auth_controller
        self.on_success = on_login_success
        self.on_swap = on_show_register
        self.is_register = is_register
        
        # Center this frame in the master
        self.place(relx=0.5, rely=0.5, anchor="center")
        self.setup_ui()

    def setup_ui(self):
        # Card container
        self.card = ctk.CTkFrame(self, width=400, fg_color=val.COLOR_Surface, corner_radius=20)
        self.card.pack(padx=20, pady=20)
        
        # Title
        title_text = "Create Account" if self.is_register else "Welcome Back"
        ctk.CTkLabel(self.card, text=title_text, font=val.FONT_HEADER, text_color=val.COLOR_TEXT).pack(pady=(40, 20), padx=40)
        
        # Register Name field
        if self.is_register:
            self.entry_name = ctk.CTkEntry(self.card, placeholder_text="Full Name", width=300, height=40,
                                           fg_color=val.COLOR_BG, border_color=val.COLOR_ACCENT, corner_radius=10, text_color=val.COLOR_TEXT)
            self.entry_name.pack(pady=10)
            
        # Email
        self.entry_email = ctk.CTkEntry(self.card, placeholder_text="Email Address", width=300, height=40,
                                        fg_color=val.COLOR_BG, border_color=val.COLOR_ACCENT, corner_radius=10, text_color=val.COLOR_TEXT)
        self.entry_email.pack(pady=10)
        
        # Password
        self.entry_pass = ctk.CTkEntry(self.card, placeholder_text="Password", show="*", width=300, height=40,
                                       fg_color=val.COLOR_BG, border_color=val.COLOR_ACCENT, corner_radius=10, text_color=val.COLOR_TEXT)
        self.entry_pass.pack(pady=10)
        
        # Main Button
        btn_text = "Sign Up" if self.is_register else "Login"
        cmd = self.do_register if self.is_register else self.do_login
        
        ctk.CTkButton(self.card, text=btn_text, command=cmd, width=300, height=45,
                      fg_color=val.COLOR_ACCENT, hover_color="#5a52d6", corner_radius=10, 
                      font=val.FONT_BODY).pack(pady=30)
        
        # Swap Link
        if self.on_swap:
            link_text = "Already have an account? Login" if self.is_register else "Don't have an account? Register"
            ctk.CTkButton(self.card, text=link_text, command=self.on_swap, fg_color="transparent", 
                          text_color=val.COLOR_TEXT_SEC, hover_color=val.COLOR_Surface).pack(pady=(0, 30))

    def do_login(self):
        email, pwd = self.entry_email.get(), self.entry_pass.get()
        success, msg = self.auth.login(email, pwd)
        if success:
            self.on_success()
        else:
            messagebox.showerror("Access Denied", msg)

    def do_register(self):
        name, email, pwd = self.entry_name.get(), self.entry_email.get(), self.entry_pass.get()
        success, msg = self.auth.register(name, email, pwd)
        if success:
            messagebox.showinfo("Success", msg)
            if self.on_swap: self.on_swap()
        else:
            messagebox.showerror("Error", msg)
