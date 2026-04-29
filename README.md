# 🍽️ College Canteen Management System

A desktop application built with Python and Tkinter that digitizes and streamlines the operations of a college canteen. It supports two user roles — **Admin** and **Student** — each with a dedicated dashboard and feature set.

---

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [Default Credentials](#default-credentials)
- [Project Structure](#project-structure)
- [Usage Guide](#usage-guide)
- [Data Storage](#data-storage)

---

## ✨ Features

### 👨‍💼 Admin
- Login with admin credentials
- View the full menu with average ratings
- Add, remove, and update menu items and prices
- View all orders with student details and timestamps
- Update order status (Waiting → Preparing → Ready → Delivered)
- View all customer reviews
- Analytics dashboard with charts:
  - Daily revenue trend (line chart)
  - Item popularity (bar chart)
  - Average ratings per item (horizontal bar chart)
  - Order status distribution (pie + bar chart)
  - Text-based statistics (total revenue, average order value, top items, etc.)

### 👨‍🎓 Student
- Register with SAP ID, name, and password
- Login and view personal dashboard
- Browse the menu with item prices and average ratings
- Place orders with item quantity selection and customization notes
- Wallet-based payment system (load funds and pay from wallet)
- Track personal order history and statuses
- Submit star ratings and comments for delivered items
- View personal review history
- Receive and read in-app notifications for order status updates

---

## 🛠️ Tech Stack

| Library       | Purpose                                      |
|---------------|----------------------------------------------|
| `tkinter`     | GUI framework for all screens and dialogs    |
| `matplotlib`  | Analytics charts and data visualizations     |
| `numpy`       | Statistical calculations for revenue reports |
| `datetime`    | Timestamping orders, reviews, notifications  |
| `random`      | Generating unique order IDs                  |

---

## ✅ Prerequisites

- Python **3.7+**
- pip (Python package manager)

---

## 📦 Installation

1. **Clone or download** this repository.

2. **Install the required dependencies:**

```bash
pip install matplotlib numpy
```

> `tkinter` comes bundled with standard Python installations. If it's missing (common on some Linux distros), install it with:
> ```bash
> sudo apt-get install python3-tk
> ```

---

## ▶️ Running the Application

```bash
python canteen_management_system_using_python.py
```

The main window will open with options to log in as Admin, log in as a Student, or register a new student account.

---

## 🔑 Default Credentials

| Role  | SAP ID | Password   |
|-------|--------|------------|
| Admin | A1001  | admin123   |

> Student accounts are created via the **Register** option on the home screen.

---

## 📁 Project Structure

```
canteen_management_system_using_python.py
│
├── DataStore               # In-memory data layer (users, menu, orders, reviews, notifications)
├── User                    # Base user class
├── Student                 # Student subclass with wallet support
├── MenuItem                # Represents a menu item
├── Order                   # Represents a placed order with computed total
└── CanteenGUI              # Main GUI application class
    ├── Login & Registration screens
    ├── Admin Dashboard & features
    ├── Student Dashboard & features
    └── Analytics module (charts + statistics)
```

---

## 📖 Usage Guide

### Student Workflow
1. Launch the app and click **Student Register** to create an account.
2. Log in using your SAP ID and password.
3. Use **Load Wallet** to add funds to your account.
4. Click **Place Order**, select items and quantities, add optional customization notes, and confirm.
5. Track your order via **My Orders**.
6. Once an order is delivered, use **Review Item** to leave a star rating and comment.
7. Check **Notifications** for real-time updates on your order status.

### Admin Workflow
1. Log in using the default admin credentials.
2. Use **Add / Remove Menu Item** or **Edit Item Price** to manage the menu.
3. Check **View All Orders** to see incoming orders.
4. Use **Update Order Status** to progress orders through the pipeline.
5. Review customer feedback under **View All Reviews**.
6. Open **Analytics** to view revenue trends, item popularity, ratings, and order summaries.

---

## 💾 Data Storage

All data (users, menu items, orders, reviews, notifications) is stored **in-memory** using Python dictionaries and lists within the `DataStore` class. Data is not persisted between sessions — restarting the application resets all data except the default admin account and the four pre-loaded menu items.

> To add persistence, the `DataStore` class can be extended to serialize data using `json`, `csv`, or a database like `sqlite3`.

---

## 🗒️ Notes

- The app window opens at **900×600** pixels.
- Order IDs are randomly generated 6-digit numbers.
- Wallet payments are validated — orders cannot be placed if the balance is insufficient.
- Reviews can only be submitted for items from **Delivered** orders.
