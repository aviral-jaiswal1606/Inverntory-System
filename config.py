import os
import customtkinter as ctk

# App Config
APP_NAME = "Inventory System"
APPEARANCE_MODE = "Dark"

# Premium Palette
COLOR_BG = "#212121"       # Deep Charcoal
COLOR_Surface = "#2b2b2b"  # Card Surface
COLOR_ACCENT = "#6C63FF"   # Electric Violet
COLOR_TEXT = "#FFFFFF"     # White
COLOR_TEXT_SEC = "#B0B0B0" # Light Grey
COLOR_DANGER = "#FF4757"   # Red for delete/danger
COLOR_SUCCESS = "#2ED573"  # Green for success

# Font Config
FONT_HEADER = ("Segoe UI", 24, "bold")
FONT_SUBHEAD = ("Segoe UI", 18, "bold")
FONT_BODY = ("Segoe UI", 14)
FONT_SIDEBAR = ("Segoe UI", 16)

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_FILE = os.path.join(DATA_DIR, "system_data.db")
RECEIPTS_DIR = os.path.join(BASE_DIR, "receipts")

# Apply Config
ctk.set_appearance_mode(APPEARANCE_MODE)
ctk.set_default_color_theme("blue") # Fallback, we will use custom colors
