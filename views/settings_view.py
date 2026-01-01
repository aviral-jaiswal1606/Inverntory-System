import customtkinter as ctk
from tkinter import messagebox
import config as val

class SettingsView(ctk.CTkFrame):
    def __init__(self, master, auth):
        super().__init__(master, fg_color=val.COLOR_BG)
        self.auth = auth
        self.setup_ui()

    def setup_ui(self):
        # Container
        card = ctk.CTkFrame(self, fg_color=val.COLOR_Surface, corner_radius=15)
        card.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(card, text="Profile Settings", font=val.FONT_HEADER).pack(pady=30, padx=40)
        
        # Determine current values (Reload to be sure)
        self.auth.refresh_user_data()
        u = self.auth.current_user
        
        ctk.CTkLabel(card, text="Display Name", font=val.FONT_SUBHEAD, text_color=val.COLOR_TEXT_SEC).pack(anchor="w", padx=30)
        self.en_name = ctk.CTkEntry(card, width=300, fg_color=val.COLOR_BG)
        self.en_name.pack(pady=(5, 20), padx=30)
        if u: self.en_name.insert(0, u.get("name", ""))
        
        ctk.CTkLabel(card, text="New Password", font=val.FONT_SUBHEAD, text_color=val.COLOR_TEXT_SEC).pack(anchor="w", padx=30)
        self.en_pass = ctk.CTkEntry(card, width=300, fg_color=val.COLOR_BG, show="*")
        self.en_pass.pack(pady=(5, 30), padx=30)
        
        ctk.CTkButton(card, text="Save Changes", command=self.save, fg_color=val.COLOR_ACCENT, width=300).pack(pady=(0, 30), padx=30)

    def save(self):
        if not self.auth.current_user: return
        n = self.en_name.get()
        p = self.en_pass.get()
        
        if not n or not p:
            messagebox.showwarning("Warning", "Fields cannot be empty")
            return
            
        ok, msg = self.auth.update_profile(self.auth.current_user['id'], n, p)
        if ok: messagebox.showinfo("Success", "Profile Updated")
        else: messagebox.showerror("Error", msg)
