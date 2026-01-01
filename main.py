import customtkinter as ctk
from tkinter import ttk
import config
from database import DatabaseManager
from controllers.auth import AuthManager
from controllers.inventory import InventoryManager
from controllers.orders import OrderManager
from views.main_window import MainWindow

def setup_styles():
    """
    Configures Tkinter standard widgets (like Treeview) to match the CustomTkinter Dark Theme.
    """
    style = ttk.Style()
    style.theme_use("clam") # 'clam' provides the best base for custom coloring
    
    # Treeview Colors
    bg_color = config.COLOR_Surface
    fg_color = config.COLOR_TEXT
    field_bg = config.COLOR_Surface
    header_bg = config.COLOR_ACCENT
    header_fg = "#FFFFFF"
    
    style.configure("Treeview", 
                    background=bg_color, 
                    foreground=fg_color, 
                    fieldbackground=field_bg,
                    borderwidth=0,
                    font=config.FONT_BODY,
                    rowheight=40)
    
    style.configure("Treeview.Heading", 
                    background=header_bg, 
                    foreground=header_fg, 
                    relief="flat",
                    font=("Segoe UI", 12, "bold"))
    
    style.map("Treeview", 
              background=[('selected', config.COLOR_ACCENT)], 
              foreground=[('selected', '#FFFFFF')])
    
    # Scrollbar
    style.configure("Vertical.TScrollbar", grep=config.COLOR_Surface, background=config.COLOR_ACCENT, troughcolor=config.COLOR_BG)

def main():
    # Initialize Core Systems
    db = DatabaseManager()
    
    # Initialize Controllers
    auth = AuthManager(db)
    inv = InventoryManager(db)
    ords = OrderManager(db)
    
    # Setup App
    app = MainWindow(db, auth, inv, ords)
    app.title(config.APP_NAME)
    
    # Apply Styles AFTER creating the root window
    setup_styles()
    
    app.mainloop()

if __name__ == "__main__":
    main()
