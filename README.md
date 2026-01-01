# 🏪 Inventory Management System

A modern, feature-rich desktop inventory management application built with Python and CustomTkinter. This system provides role-based access control with separate interfaces for Administrators, Managers, and Customers.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-5.0+-green.svg)
![SQLite](https://img.shields.io/badge/Database-SQLite-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## ✨ Features

### 🔐 Authentication & Authorization
- Secure login/registration system
- Role-based access control (Admin, Manager, Customer)
- New customer registration bonus ($10,000 starting balance)

### 📦 Inventory Management
- Add, view, and delete inventory items
- Track quantity, cost price, and selling price
- Category-based organization

### 🛒 Order Processing
- Shopping cart functionality for customers
- Coupon/discount system
- Automatic receipt generation
- Balance management

### 👥 User Management (Admin)
- Create and manage user accounts
- Assign roles (Admin, Manager, Customer)
- View order history

### 🎨 Modern UI
- Dark mode interface
- Responsive design
- Clean, professional aesthetics

---

## 🛠️ Technology Stack

| Component | Technology |
|-----------|------------|
| **Language** | Python 3.8+ |
| **GUI Framework** | CustomTkinter |
| **Database** | SQLite |
| **Architecture** | MVC (Model-View-Controller) |

---

## 📁 Project Structure

```
Inventory-System/
├── main.py                 # Application entry point
├── config.py               # Configuration settings
├── database.py             # Database management
├── controllers/
│   ├── auth.py             # Authentication logic
│   ├── inventory.py        # Inventory operations
│   └── orders.py           # Order processing
├── views/
│   ├── main_window.py      # Main application window
│   ├── login_view.py       # Login/Register screen
│   ├── admin_view.py       # Admin dashboard
│   ├── manager_view.py     # Manager dashboard
│   ├── customer_view.py    # Customer dashboard
│   └── settings_view.py    # User settings
├── utils/
│   └── pdf_generator.py    # Receipt generation
├── data/                   # Database storage
└── receipts/               # Generated receipts
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone the Repository
```bash
git clone https://github.com/aviral-jaiswal1606/Inverntory-System.git
cd Inverntory-System
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
```

### Step 3: Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### Step 4: Install Dependencies
```bash
pip install customtkinter
```

### Step 5: Run the Application
```bash
python main.py
```

---

## 🔑 Default Credentials

| Role | Email | Password |
|------|-------|----------|
| **Admin** | admin | admin123 |

> ⚠️ **Important:** Change the default admin password after first login!

---

## 📸 Screenshots

*Coming soon...*

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Aviral Jaiswal**

- GitHub: [@aviral-jaiswal1606](https://github.com/aviral-jaiswal1606)

---

<p align="center">Made with ❤️ using Python and CustomTkinter</p>
