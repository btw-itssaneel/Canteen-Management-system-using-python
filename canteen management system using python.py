import random
from datetime import datetime
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from tkinter import font as tkfont

# Data Store
class DataStore:
    """Manages all application data using dictionaries and lists."""

    def __init__(self):
        # Default admin account
        self.users = {
            'A1001': {'name': 'Admin User', 'password': 'admin123',
                      'role': 'Admin', 'wallet_balance': 0.0}
        }

        # Menu items stored as { id: {name, price} }
        self._next_menu_id = 1
        self.menu_items = {}
        for name, price in [('Veg Sandwich', 50), ('Cheese Maggi', 70),
                             ('Cold Coffee', 60), ('Pav Bhaji', 80)]:
            self.menu_items[self._next_menu_id] = {'name': name, 'price': price}
            self._next_menu_id += 1

        # Orders stored as { order_id: {student_sap, total, status, is_paid, timestamp} }
        self.orders = {}

        # Each order's individual items stored as a list of dicts
        self.order_items = []

        # Customer reviews stored as a list of dicts
        self.reviews = []

        # Notifications stored as { id: {student_sap, order_id, message, status, timestamp, is_read} }
        self._next_notif_id = 1
        self.notifications = {}

    # User helpers

    def get_user(self, sap_id):
        return self.users.get(sap_id)

    def add_user(self, sap_id, name, password, role, wallet_balance=0.0):
        self.users[sap_id] = {'name': name, 'password': password,
                               'role': role, 'wallet_balance': wallet_balance}

    def update_wallet(self, sap_id, new_balance):
        if sap_id in self.users:
            self.users[sap_id]['wallet_balance'] = new_balance

    def get_menu_items(self):
        """Return list of (id, name, price) tuples."""
        return [(mid, v['name'], v['price']) for mid, v in self.menu_items.items()]

    def add_menu_item(self, name, price):
        self.menu_items[self._next_menu_id] = {'name': name, 'price': price}
        self._next_menu_id += 1

    def remove_menu_item(self, item_id):
        self.menu_items.pop(item_id, None)

    def update_menu_price(self, item_id, new_price):
        if item_id in self.menu_items:
            self.menu_items[item_id]['price'] = new_price

    def add_order(self, order_id, student_sap, total, status, is_paid, timestamp):
        self.orders[order_id] = {
            'student_sap': student_sap, 'total': total,
            'status': status, 'is_paid': is_paid, 'timestamp': timestamp
        }

    def add_order_item(self, order_id, item_name, quantity, price, customization):
        self.order_items.append({
            'order_id': order_id, 'item_name': item_name,
            'quantity': quantity, 'price': price, 'customization': customization
        })

    def get_student_orders(self, sap_id):
        """Return list of (order_id, total, status, timestamp) sorted newest first."""
        result = [
            (oid, o['total'], o['status'], o['timestamp'])
            for oid, o in self.orders.items()
            if o['student_sap'] == sap_id
        ]
        return sorted(result, key=lambda x: x[3], reverse=True)

    def get_all_orders(self):
        """Return list of (order_id, sap, name, total, status, timestamp) newest first."""
        result = []
        for oid, o in self.orders.items():
            user = self.users.get(o['student_sap'], {})
            result.append((oid, o['student_sap'], user.get('name', '?'),
                           o['total'], o['status'], o['timestamp']))
        return sorted(result, key=lambda x: x[5], reverse=True)

    def get_pending_orders(self):
        """Return list of (order_id, student_name, status) for non-delivered orders."""
        result = []
        for oid, o in self.orders.items():
            if o['status'] != 'Delivered':
                name = self.users.get(o['student_sap'], {}).get('name', '?')
                result.append((oid, name, o['status']))
        return sorted(result, key=lambda x: self.orders[x[0]]['timestamp'], reverse=True)

    def update_order_status(self, order_id, new_status):
        if order_id in self.orders:
            self.orders[order_id]['status'] = new_status

    def add_review(self, item_name, student_sap, rating, comment, timestamp):
        self.reviews.append({
            'item_name': item_name, 'student_sap': student_sap,
            'rating': rating, 'comment': comment, 'timestamp': timestamp
        })

    def get_avg_rating(self, item_name):
        item_reviews = [r['rating'] for r in self.reviews if r['item_name'] == item_name]
        return sum(item_reviews) / len(item_reviews) if item_reviews else None

    def get_delivered_items_for_student(self, sap_id):
        """Items from orders that are Delivered, for a specific student."""
        delivered_order_ids = {
            oid for oid, o in self.orders.items()
            if o['student_sap'] == sap_id and o['status'] == 'Delivered'
        }
        items = list({
            oi['item_name'] for oi in self.order_items
            if oi['order_id'] in delivered_order_ids
        })
        return items

    def get_student_reviews(self, sap_id):
        result = [r for r in self.reviews if r['student_sap'] == sap_id]
        return sorted(result, key=lambda x: x['timestamp'], reverse=True)

    def get_all_reviews(self):
        result = []
        for r in self.reviews:
            user = self.users.get(r['student_sap'], {})
            result.append((r['item_name'], user.get('name', '?'),
                           r['rating'], r['comment'], r['timestamp']))
        return sorted(result, key=lambda x: x[4], reverse=True)

    def add_notification(self, student_sap, order_id, message, status, timestamp):
        nid = self._next_notif_id
        self.notifications[nid] = {
            'student_sap': student_sap, 'order_id': order_id,
            'message': message, 'status': status,
            'timestamp': timestamp, 'is_read': False
        }
        self._next_notif_id += 1

    def get_notifications(self, sap_id):
        result = [
            (nid, n['order_id'], n['message'], n['status'], n['timestamp'], n['is_read'])
            for nid, n in self.notifications.items()
            if n['student_sap'] == sap_id
        ]
        return sorted(result, key=lambda x: x[4], reverse=True)

    def mark_notification_read(self, notif_id):
        if notif_id in self.notifications:
            self.notifications[notif_id]['is_read'] = True

    def count_unread_notifications(self, sap_id):
        return sum(
            1 for n in self.notifications.values()
            if n['student_sap'] == sap_id and not n['is_read']
        )

    # Analytics helpers

    def get_daily_revenue(self):
        """Return list of (date_str, revenue) sorted by date."""
        daily = {}
        for o in self.orders.values():
            date = o['timestamp'][:10]
            daily[date] = daily.get(date, 0) + o['total']
        return sorted(daily.items())

    def get_item_popularity(self):
        """Return list of (item_name, total_qty) sorted by qty desc."""
        qty_map = {}
        for oi in self.order_items:
            qty_map[oi['item_name']] = qty_map.get(oi['item_name'], 0) + oi['quantity']
        return sorted(qty_map.items(), key=lambda x: x[1], reverse=True)

    def get_item_avg_ratings(self):
        """Return list of (item_name, avg_rating)."""
        rating_map = {}
        for r in self.reviews:
            rating_map.setdefault(r['item_name'], []).append(r['rating'])
        return [(name, sum(vals) / len(vals)) for name, vals in rating_map.items()]

    def get_order_status_counts(self):
        """Return list of (status, count)."""
        counts = {}
        for o in self.orders.values():
            counts[o['status']] = counts.get(o['status'], 0) + 1
        return list(counts.items())

    def get_all_order_totals(self):
        return [o['total'] for o in self.orders.values()]

    def get_item_rating_details(self):
        """Return list of (item_name, avg_rating, review_count) sorted by avg desc."""
        rating_map = {}
        for r in self.reviews:
            rating_map.setdefault(r['item_name'], []).append(r['rating'])
        result = [(name, sum(vals)/len(vals), len(vals))
                  for name, vals in rating_map.items()]
        return sorted(result, key=lambda x: x[1], reverse=True)


# User Classes
class User:
    def __init__(self, sap_id, name, password, role):
        self.sap_id = sap_id
        self.name = name
        self.password = password
        self.role = role

class Student(User):
    def __init__(self, sap_id, name, password, wallet_balance=0):
        super().__init__(sap_id, name, password, "Student")
        self.wallet_balance = wallet_balance

# Menu and Order Classes
class MenuItem:
    def __init__(self, item_id, name, price):
        self.id = item_id
        self.name = name
        self.price = price

class Order:
    def __init__(self, order_id, student, items, status="Waiting", is_paid=False, timestamp=None):
        self.order_id = order_id
        self.student = student
        self.items = items
        self.status = status
        self.total = sum(item['menu_item'].price * item['quantity'] for item in items)
        self.is_paid = is_paid
        self.timestamp = timestamp if timestamp else datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Main GUI Application
class CanteenGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("College Canteen Management System")
        self.root.geometry("900x600")
        self.root.configure(bg="#f0f0f0")

        self.data = DataStore()
        self.current_user = None
        self.menu_items = []

        # Custom fonts
        self.title_font = tkfont.Font(family="Helvetica", size=16, weight="bold")
        self.normal_font = tkfont.Font(family="Helvetica", size=10)

        self.show_login_screen()

    def clear_window(self):
        """Clear all widgets from window"""
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login_screen(self):
        """Display login/register screen"""
        self.clear_window()

        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(expand=True)

        title_label = tk.Label(main_frame, text="COLLEGE CANTEEN MANAGEMENT SYSTEM",
                               font=("Helvetica", 24, "bold"), bg="#f0f0f0", fg="#2c3e50")
        title_label.pack(pady=30)

        btn_frame = tk.Frame(main_frame, bg="#f0f0f0")
        btn_frame.pack(pady=40)

        admin_btn = tk.Button(btn_frame, text=" Admin Login",
                             command=self.show_admin_login,
                             bg="#3498db", fg="white", font=("Helvetica", 12, "bold"),
                             width=20, height=2, relief=tk.RAISED, bd=3)
        admin_btn.pack(pady=10)

        student_btn = tk.Button(btn_frame, text="👨‍🎓 Student Login",
                               command=self.show_student_login,
                               bg="#2ecc71", fg="white", font=("Helvetica", 12, "bold"),
                               width=20, height=2, relief=tk.RAISED, bd=3)
        student_btn.pack(pady=10)

        register_btn = tk.Button(btn_frame, text=" Student Register",
                                command=self.show_student_register,
                                bg="#0ee9d3", fg="white", font=("Helvetica", 12, "bold"),
                                width=20, height=2, relief=tk.RAISED, bd=3)
        register_btn.pack(pady=10)

        exit_btn = tk.Button(btn_frame, text="Exit",
                            command=self.root.quit,
                            bg="#e74c3c", fg="white", font=("Helvetica", 12, "bold"),
                            width=20, height=2, relief=tk.RAISED, bd=3)
        exit_btn.pack(pady=10)

    def show_admin_login(self):
        """Show admin login form"""
        self.clear_window()

        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(expand=True)

        tk.Label(main_frame, text="👨‍💼 Admin Login",
                font=("Helvetica", 20, "bold"), bg="#f0f0f0").pack(pady=30)

        tk.Label(main_frame, text="SAP ID:", font=("Helvetica", 12), bg="#f0f0f0").pack(pady=5)
        sap_entry = tk.Entry(main_frame, font=("Helvetica", 12), width=30)
        sap_entry.pack(pady=5)

        tk.Label(main_frame, text="Password:", font=("Helvetica", 12), bg="#f0f0f0").pack(pady=5)
        password_entry = tk.Entry(main_frame, font=("Helvetica", 12), width=30, show="*")
        password_entry.pack(pady=5)

        def login():
            sap = sap_entry.get()
            password = password_entry.get()
            user = self.data.get_user(sap)
            if user and user['password'] == password and user['role'] == 'Admin':
                self.current_user = User(sap, user['name'], user['password'], 'Admin')
                messagebox.showinfo("Success", f"Welcome, {self.current_user.name}!")
                self.show_admin_dashboard()
            else:
                messagebox.showerror("Error", "Invalid SAP ID or Password")

        login_btn = tk.Button(main_frame, text="Login", command=login,
                             bg="#3498db", fg="white", font=("Helvetica", 12, "bold"),
                             width=15, height=2)
        login_btn.pack(pady=20)

        back_btn = tk.Button(main_frame, text="← Back", command=self.show_login_screen,
                            bg="#95a5a6", fg="white", font=("Helvetica", 10))
        back_btn.pack(pady=10)

    def show_student_login(self):
        """Show student login form"""
        self.clear_window()

        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(expand=True)

        tk.Label(main_frame, text="👨‍🎓 Student Login",
                font=("Helvetica", 20, "bold"), bg="#f0f0f0").pack(pady=30)

        tk.Label(main_frame, text="SAP ID:", font=("Helvetica", 12), bg="#f0f0f0").pack(pady=5)
        sap_entry = tk.Entry(main_frame, font=("Helvetica", 12), width=30)
        sap_entry.pack(pady=5)

        tk.Label(main_frame, text="Password:", font=("Helvetica", 12), bg="#f0f0f0").pack(pady=5)
        password_entry = tk.Entry(main_frame, font=("Helvetica", 12), width=30, show="*")
        password_entry.pack(pady=5)

        def login():
            sap = sap_entry.get()
            password = password_entry.get()
            user = self.data.get_user(sap)
            if user and user['password'] == password and user['role'] == 'Student':
                self.current_user = Student(sap, user['name'], user['password'],
                                            user['wallet_balance'])
                messagebox.showinfo("Success", f"Welcome, {self.current_user.name}!")
                self.show_student_dashboard()
            else:
                messagebox.showerror("Error", "Invalid SAP ID or Password")

        login_btn = tk.Button(main_frame, text="Login", command=login,
                             bg="#2ecc71", fg="white", font=("Helvetica", 12, "bold"),
                             width=15, height=2)
        login_btn.pack(pady=20)

        back_btn = tk.Button(main_frame, text="← Back", command=self.show_login_screen,
                            bg="#95a5a6", fg="white", font=("Helvetica", 10))
        back_btn.pack(pady=10)

    def show_student_register(self):
        """Show student registration form"""
        self.clear_window()

        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(expand=True)

        tk.Label(main_frame, text="📝 Student Registration",
                font=("Helvetica", 20, "bold"), bg="#f0f0f0").pack(pady=30)

        tk.Label(main_frame, text="SAP ID:", font=("Helvetica", 12), bg="#f0f0f0").pack(pady=5)
        sap_entry = tk.Entry(main_frame, font=("Helvetica", 12), width=30)
        sap_entry.pack(pady=5)

        tk.Label(main_frame, text="Name:", font=("Helvetica", 12), bg="#f0f0f0").pack(pady=5)
        name_entry = tk.Entry(main_frame, font=("Helvetica", 12), width=30)
        name_entry.pack(pady=5)

        tk.Label(main_frame, text="Password:", font=("Helvetica", 12), bg="#f0f0f0").pack(pady=5)
        password_entry = tk.Entry(main_frame, font=("Helvetica", 12), width=30, show="*")
        password_entry.pack(pady=5)

        def register():
            sap = sap_entry.get()
            name = name_entry.get()
            password = password_entry.get()

            if not sap or not name or not password:
                messagebox.showerror("Error", "All fields are required")
                return

            if self.data.get_user(sap):
                messagebox.showerror("Error", "SAP ID already registered")
                return

            self.data.add_user(sap, name, password, 'Student', 0.0)
            self.current_user = Student(sap, name, password, 0)
            messagebox.showinfo("Success", f"Student {name} registered successfully!")
            self.show_student_dashboard()

        register_btn = tk.Button(main_frame, text="Register", command=register,
                                bg="#9b59b6", fg="white", font=("Helvetica", 12, "bold"),
                                width=15, height=2)
        register_btn.pack(pady=20)

        back_btn = tk.Button(main_frame, text="← Back", command=self.show_login_screen,
                            bg="#95a5a6", fg="white", font=("Helvetica", 10))
        back_btn.pack(pady=10)

    def show_student_dashboard(self):
        """Show student dashboard"""
        self.clear_window()

        # Sync wallet balance from store
        user = self.data.get_user(self.current_user.sap_id)
        if user:
            self.current_user.wallet_balance = user['wallet_balance']

        top_frame = tk.Frame(self.root, bg="#2ecc71", height=80)
        top_frame.pack(fill=tk.X)

        tk.Label(top_frame, text=f"👨‍🎓 {self.current_user.name}",
                font=("Helvetica", 16, "bold"), bg="#2ecc71", fg="white").pack(side=tk.LEFT, padx=20, pady=10)

        tk.Label(top_frame, text=f"💰 Wallet: Rs.{self.current_user.wallet_balance:.2f}",
                font=("Helvetica", 14, "bold"), bg="#2ecc71", fg="white").pack(side=tk.RIGHT, padx=20, pady=10)

        unread_count = self.data.count_unread_notifications(self.current_user.sap_id)
        if unread_count > 0:
            notif_label = tk.Label(top_frame, text=f"🔔 {unread_count} New Notifications",
                                  font=("Helvetica", 12, "bold"), bg="#e74c3c", fg="white",
                                  padx=10, pady=5)
            notif_label.pack(side=tk.RIGHT, padx=20)

        btn_frame = tk.Frame(self.root, bg="#f0f0f0")
        btn_frame.pack(expand=True)

        buttons = [
            ("📋 View Menu", self.view_menu),
            ("🛒 Place Order", self.place_order),
            ("📦 My Orders", self.view_my_orders),
            ("💳 Load Wallet", self.load_wallet),
            ("⭐ Review Item", self.review_item),
            ("📝 My Reviews", self.view_my_reviews),
            ("🔔 Notifications", self.view_notifications),
            ("🚪 Logout", self.logout)
        ]

        for i, (text, command) in enumerate(buttons):
            btn = tk.Button(btn_frame, text=text, command=command,
                          bg="#3498db" if i % 2 == 0 else "#1abc9c",
                          fg="white", font=("Helvetica", 12, "bold"),
                          width=25, height=2, relief=tk.RAISED, bd=3)
            btn.pack(pady=8)

    def show_admin_dashboard(self):
        """Show admin dashboard"""
        self.clear_window()

        top_frame = tk.Frame(self.root, bg="#3498db", height=80)
        top_frame.pack(fill=tk.X)

        tk.Label(top_frame, text=f"👨‍💼 Admin: {self.current_user.name}",
                font=("Helvetica", 16, "bold"), bg="#3498db", fg="white").pack(side=tk.LEFT, padx=20, pady=25)

        btn_frame = tk.Frame(self.root, bg="#f0f0f0")
        btn_frame.pack(expand=True)

        buttons = [
            ("📋 View Menu", self.view_menu),
            ("➕ Add Menu Item", self.add_menu_item),
            ("➖ Remove Menu Item", self.remove_menu_item),
            ("✏️ Edit Item Price", self.edit_item_price),
            ("📦 View All Orders", self.view_all_orders),
            ("🔄 Update Order Status", self.update_order_status),
            ("⭐ View All Reviews", self.view_all_reviews),
            ("📊 Analytics", self.show_analytics),
            ("🚪 Logout", self.logout)
        ]

        for i, (text, command) in enumerate(buttons):
            btn = tk.Button(btn_frame, text=text, command=command,
                          bg="#3498db" if i % 2 == 0 else "#2980b9",
                          fg="white", font=("Helvetica", 12, "bold"),
                          width=25, height=2, relief=tk.RAISED, bd=3)
            btn.pack(pady=8)

    def view_menu(self):
        """Display menu in a new window"""
        menu_window = tk.Toplevel(self.root)
        menu_window.title("Menu")
        menu_window.geometry("600x500")

        tk.Label(menu_window, text="📋 MENU", font=("Helvetica", 18, "bold")).pack(pady=10)

        tree_frame = tk.Frame(menu_window)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        tree = ttk.Treeview(tree_frame, columns=("Item", "Price", "Rating"), show="headings", height=15)
        tree.heading("Item", text="Item Name")
        tree.heading("Price", text="Price (Rs.)")
        tree.heading("Rating", text="Avg Rating")
        tree.column("Item", width=250)
        tree.column("Price", width=100)
        tree.column("Rating", width=100)

        for item_id, name, price in self.data.get_menu_items():
            avg_rating = self.data.get_avg_rating(name)
            rating_text = f"{avg_rating:.1f}/5.0" if avg_rating is not None else "No ratings"
            tree.insert("", tk.END, values=(name, f"Rs.{price}", rating_text))

        tree.pack(fill=tk.BOTH, expand=True)

        tk.Button(menu_window, text="Close", command=menu_window.destroy,
                 bg="#95a5a6", fg="white", font=("Helvetica", 10)).pack(pady=10)

    def place_order(self):
        """Place order window"""
        order_window = tk.Toplevel(self.root)
        order_window.title("Place Order")
        order_window.geometry("700x600")

        tk.Label(order_window, text="🛒 Place Order", font=("Helvetica", 18, "bold")).pack(pady=10)

        menu_items = self.data.get_menu_items()
        if not menu_items:
            messagebox.showinfo("Info", "Menu is empty")
            order_window.destroy()
            return

        order_items = []

        menu_frame = tk.LabelFrame(order_window, text="Select Items", font=("Helvetica", 12, "bold"))
        menu_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        canvas = tk.Canvas(menu_frame)
        scrollbar = tk.Scrollbar(menu_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        item_vars = {}
        custom_vars = {}

        for item_id, name, price in menu_items:
            item_frame = tk.Frame(scrollable_frame)
            item_frame.pack(fill=tk.X, padx=10, pady=5)

            tk.Label(item_frame, text=f"{name} - Rs.{price}",
                    font=("Helvetica", 11), width=25, anchor="w").pack(side=tk.LEFT)

            tk.Label(item_frame, text="Qty:", font=("Helvetica", 10)).pack(side=tk.LEFT, padx=5)
            qty_var = tk.IntVar(value=0)
            qty_spin = tk.Spinbox(item_frame, from_=0, to=10, textvariable=qty_var, width=5)
            qty_spin.pack(side=tk.LEFT, padx=5)

            tk.Label(item_frame, text="Custom:", font=("Helvetica", 10)).pack(side=tk.LEFT, padx=5)
            custom_var = tk.StringVar()
            custom_entry = tk.Entry(item_frame, textvariable=custom_var, width=15)
            custom_entry.pack(side=tk.LEFT)

            item_vars[item_id] = (name, price, qty_var)
            custom_vars[item_id] = custom_var

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        total_label = tk.Label(order_window, text="Total: Rs.0",
                              font=("Helvetica", 14, "bold"), fg="#e74c3c")
        total_label.pack(pady=10)

        def place_order_action():
            selected_items = []
            total = 0

            for item_id, (name, price, qty_var) in item_vars.items():
                qty = qty_var.get()
                if qty > 0:
                    customization = custom_vars[item_id].get()
                    selected_items.append({
                        'menu_item': MenuItem(item_id, name, price),
                        'quantity': qty,
                        'customization': customization
                    })
                    total += price * qty

            if not selected_items:
                messagebox.showwarning("Warning", "No items selected")
                return

            order_window.withdraw()
            self.show_payment_gateway(total, selected_items, order_window)

        tk.Button(order_window, text="Proceed to Payment", command=place_order_action,
                 bg="#e67e22", fg="white", font=("Helvetica", 12, "bold"),
                 width=20, height=2).pack(pady=10)

    def show_payment_gateway(self, total, selected_items, parent_window):
        """Simulated Payment Gateway Window"""
        payment_window = tk.Toplevel(self.root)
        payment_window.title("Simulated Payment Gateway")
        payment_window.geometry("500x350")
        payment_window.protocol("WM_DELETE_WINDOW",
                                 lambda: self.cancel_payment(payment_window, parent_window))

        tk.Label(payment_window, text="💳 External Payment Gateway",
                font=("Helvetica", 20, "bold"), fg="#2c3e50").pack(pady=20)

        tk.Label(payment_window, text=f"Order Total: Rs.{total:.2f}",
                font=("Helvetica", 16, "bold"), fg="#e74c3c").pack(pady=10)

        tk.Label(payment_window, text="Select Payment Method:", font=("Helvetica", 12)).pack(pady=5)

        payment_method = tk.StringVar(value="Wallet")

        method_frame = tk.Frame(payment_window)
        method_frame.pack(pady=10)

        tk.Radiobutton(method_frame,
                       text=f"Canteen Wallet (Rs.{self.current_user.wallet_balance:.2f})",
                       variable=payment_method, value="Wallet",
                       font=("Helvetica", 11)).pack(side=tk.LEFT, padx=10)

        tk.Radiobutton(method_frame, text="Credit/Debit Card (Mock)",
                       variable=payment_method, value="Card",
                       font=("Helvetica", 11)).pack(side=tk.LEFT, padx=10)

        tk.Radiobutton(method_frame, text="UPI/Netbanking (Mock)",
                       variable=payment_method, value="UPI",
                       font=("Helvetica", 11)).pack(side=tk.LEFT, padx=10)

        def process_payment():
            method = payment_method.get()

            if method == "Wallet":
                if self.current_user.wallet_balance < total:
                    messagebox.showerror(
                        "Error",
                        f"Insufficient Wallet Balance! Need Rs.{total:.2f}, "
                        f"Have Rs.{self.current_user.wallet_balance:.2f}"
                    )
                    return
                self.current_user.wallet_balance -= total
                self.data.update_wallet(self.current_user.sap_id,
                                        self.current_user.wallet_balance)

            elif method in ["Card", "UPI"]:
                messagebox.showinfo("Simulated Success",
                                    f"Mock {method} payment for Rs.{total:.2f} successful!")

            self.finalize_order(total, selected_items)
            payment_window.destroy()
            parent_window.destroy()
            self.show_student_dashboard()

        tk.Button(payment_window, text="Pay Now", command=process_payment,
                 bg="#2ecc71", fg="white", font=("Helvetica", 14, "bold"),
                 width=15, height=2).pack(pady=20)

        tk.Button(payment_window, text="Cancel Payment",
                 command=lambda: self.cancel_payment(payment_window, parent_window),
                 bg="#e74c3c", fg="white", font=("Helvetica", 10)).pack(pady=10)

    def cancel_payment(self, payment_window, parent_window):
        """Handles cancellation of the payment process."""
        messagebox.showinfo("Canceled", "Payment canceled. You can modify your order.")
        payment_window.destroy()
        parent_window.deiconify()

    def finalize_order(self, total, selected_items):
        """Saves the confirmed order and its items."""
        order_id = random.randint(1000, 9999)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self.data.add_order(order_id, self.current_user.sap_id,
                            total, 'Waiting', True, timestamp)

        for item in selected_items:
            self.data.add_order_item(
                order_id, item['menu_item'].name,
                item['quantity'], item['menu_item'].price,
                item['customization']
            )

        messagebox.showinfo("Success",
                            f"Order placed and paid successfully!\n"
                            f"Order ID: {order_id}\nTotal: Rs.{total:.2f}")

    def view_my_orders(self):
        """View student's orders"""
        orders_window = tk.Toplevel(self.root)
        orders_window.title("My Orders")
        orders_window.geometry("800x500")

        tk.Label(orders_window, text="📦 My Orders", font=("Helvetica", 18, "bold")).pack(pady=10)

        tree_frame = tk.Frame(orders_window)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        tree = ttk.Treeview(tree_frame,
                            columns=("Order ID", "Total", "Status", "Date"),
                            show="headings", height=15)
        tree.heading("Order ID", text="Order ID")
        tree.heading("Total", text="Total (Rs.)")
        tree.heading("Status", text="Status")
        tree.heading("Date", text="Date")
        tree.column("Order ID", width=100)
        tree.column("Total", width=100)
        tree.column("Status", width=150)
        tree.column("Date", width=200)

        orders = self.data.get_student_orders(self.current_user.sap_id)

        for order_id, total, status, timestamp in orders:
            tag = ""
            if status == "Ready":
                tag = "ready"
            elif status == "Delivered":
                tag = "delivered"
            tree.insert("", tk.END,
                        values=(order_id, f"Rs.{total}", status, timestamp),
                        tags=(tag,))

        tree.tag_configure("ready", background="#90EE90")
        tree.tag_configure("delivered", background="#D3D3D3")
        tree.pack(fill=tk.BOTH, expand=True)

        tk.Button(orders_window, text="Close", command=orders_window.destroy,
                 bg="#95a5a6", fg="white", font=("Helvetica", 10)).pack(pady=10)

    def load_wallet(self):
        """Load money into wallet"""
        wallet_window = tk.Toplevel(self.root)
        wallet_window.title("Load Wallet")
        wallet_window.geometry("400x300")

        tk.Label(wallet_window, text="💳 Load Wallet", font=("Helvetica", 18, "bold")).pack(pady=20)

        # Sync balance
        user = self.data.get_user(self.current_user.sap_id)
        if user:
            self.current_user.wallet_balance = user['wallet_balance']

        tk.Label(wallet_window,
                text=f"Current Balance: Rs.{self.current_user.wallet_balance:.2f}",
                font=("Helvetica", 14)).pack(pady=10)

        tk.Label(wallet_window, text="Enter Amount:", font=("Helvetica", 12)).pack(pady=10)
        amount_entry = tk.Entry(wallet_window, font=("Helvetica", 12), width=20)
        amount_entry.pack(pady=10)

        def add_amount():
            try:
                amount = float(amount_entry.get())
                if amount <= 0:
                    messagebox.showerror("Error", "Amount must be greater than 0")
                    return
            except ValueError:
                messagebox.showerror("Error", "Invalid amount")
                return

            self.current_user.wallet_balance += amount
            self.data.update_wallet(self.current_user.sap_id,
                                    self.current_user.wallet_balance)

            messagebox.showinfo("Success",
                                f"Rs.{amount:.2f} added!\n"
                                f"New Balance: Rs.{self.current_user.wallet_balance:.2f}")
            wallet_window.destroy()
            self.show_student_dashboard()

        tk.Button(wallet_window, text="Add Money", command=add_amount,
                 bg="#2ecc71", fg="white", font=("Helvetica", 12, "bold"),
                 width=15, height=2).pack(pady=20)

    def review_item(self):
        """Review a food item"""
        review_window = tk.Toplevel(self.root)
        review_window.title("Review Item")
        review_window.geometry("500x400")

        tk.Label(review_window, text="⭐ Review Food Item",
                font=("Helvetica", 18, "bold")).pack(pady=20)

        items = self.data.get_delivered_items_for_student(self.current_user.sap_id)

        if not items:
            messagebox.showinfo("Info",
                                "You can only review items you have ordered and received")
            review_window.destroy()
            return

        tk.Label(review_window, text="Select Item:", font=("Helvetica", 12)).pack(pady=10)
        item_var = tk.StringVar()
        item_dropdown = ttk.Combobox(review_window, textvariable=item_var, values=items,
                                     font=("Helvetica", 11), state="readonly", width=25)
        item_dropdown.pack(pady=5)

        tk.Label(review_window, text="Rating (1-5 stars):", font=("Helvetica", 12)).pack(pady=10)
        rating_var = tk.IntVar(value=5)
        rating_frame = tk.Frame(review_window)
        rating_frame.pack(pady=5)

        for i in range(1, 6):
            tk.Radiobutton(rating_frame, text=f"{i}⭐", variable=rating_var, value=i,
                          font=("Helvetica", 11)).pack(side=tk.LEFT, padx=5)

        tk.Label(review_window, text="Comment (optional):", font=("Helvetica", 12)).pack(pady=10)
        comment_text = tk.Text(review_window, height=5, width=40, font=("Helvetica", 10))
        comment_text.pack(pady=5)

        def submit_review():
            item_name = item_var.get()
            if not item_name:
                messagebox.showerror("Error", "Please select an item")
                return

            rating = rating_var.get()
            comment = comment_text.get("1.0", tk.END).strip()
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            self.data.add_review(item_name, self.current_user.sap_id,
                                 rating, comment, timestamp)

            messagebox.showinfo("Success", f"Review submitted for {item_name}!")
            review_window.destroy()

        tk.Button(review_window, text="Submit Review", command=submit_review,
                 bg="#f39c12", fg="white", font=("Helvetica", 12, "bold"),
                 width=15, height=2).pack(pady=20)

    def view_my_reviews(self):
        """View student's reviews"""
        reviews_window = tk.Toplevel(self.root)
        reviews_window.title("My Reviews")
        reviews_window.geometry("700x500")

        tk.Label(reviews_window, text="📝 My Reviews",
                font=("Helvetica", 18, "bold")).pack(pady=10)

        text_frame = tk.Frame(reviews_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        text_widget = tk.Text(text_frame, wrap=tk.WORD, yscrollcommand=scrollbar.set,
                             font=("Helvetica", 10))
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_widget.yview)

        reviews = self.data.get_student_reviews(self.current_user.sap_id)

        if not reviews:
            text_widget.insert(tk.END, "You haven't reviewed any items yet.")
        else:
            for r in reviews:
                text_widget.insert(tk.END, f"{'='*60}\n")
                text_widget.insert(tk.END, f"Item: {r['item_name']}\n")
                text_widget.insert(tk.END,
                                   f"Rating: {'⭐' * r['rating']} ({r['rating']}/5)\n")
                text_widget.insert(tk.END, f"Date: {r['timestamp']}\n")
                if r['comment']:
                    text_widget.insert(tk.END, f"Comment: {r['comment']}\n")
                text_widget.insert(tk.END, f"{'='*60}\n\n")

        text_widget.config(state=tk.DISABLED)

        tk.Button(reviews_window, text="Close", command=reviews_window.destroy,
                 bg="#95a5a6", fg="white", font=("Helvetica", 10)).pack(pady=10)

    def view_notifications(self):
        """View notifications"""
        notif_window = tk.Toplevel(self.root)
        notif_window.title("Notifications")
        notif_window.geometry("700x500")

        tk.Label(notif_window, text="🔔 Notifications",
                font=("Helvetica", 18, "bold")).pack(pady=10)

        text_frame = tk.Frame(notif_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        text_widget = tk.Text(text_frame, wrap=tk.WORD, yscrollcommand=scrollbar.set,
                             font=("Helvetica", 10))
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_widget.yview)

        notifications = self.data.get_notifications(self.current_user.sap_id)

        if not notifications:
            text_widget.insert(tk.END, "No notifications.")
        else:
            for notif_id, order_id, message, status, timestamp, is_read in notifications:
                read_status = "[READ]" if is_read else "[UNREAD]"
                text_widget.insert(tk.END, f"{read_status} {timestamp}\n")

                if status == "Ready":
                    text_widget.insert(tk.END, f">>> {message} <<<\n", "ready")
                else:
                    text_widget.insert(tk.END, f"{message}\n")

                text_widget.insert(tk.END, f"{'-'*60}\n\n")

                if not is_read:
                    self.data.mark_notification_read(notif_id)

        text_widget.tag_configure("ready", foreground="#e74c3c",
                                  font=("Helvetica", 10, "bold"))
        text_widget.config(state=tk.DISABLED)

        tk.Button(notif_window, text="Close", command=notif_window.destroy,
                 bg="#95a5a6", fg="white", font=("Helvetica", 10)).pack(pady=10)

    def add_menu_item(self):
        """Add new menu item (Admin)"""
        add_window = tk.Toplevel(self.root)
        add_window.title("Add Menu Item")
        add_window.geometry("400x300")

        tk.Label(add_window, text="➕ Add Menu Item",
                font=("Helvetica", 18, "bold")).pack(pady=20)

        tk.Label(add_window, text="Item Name:", font=("Helvetica", 12)).pack(pady=5)
        name_entry = tk.Entry(add_window, font=("Helvetica", 12), width=25)
        name_entry.pack(pady=5)

        tk.Label(add_window, text="Price (Rs.):", font=("Helvetica", 12)).pack(pady=5)
        price_entry = tk.Entry(add_window, font=("Helvetica", 12), width=25)
        price_entry.pack(pady=5)

        def add_item():
            name = name_entry.get().strip()
            if not name:
                messagebox.showerror("Error", "Item name cannot be empty")
                return

            try:
                price = float(price_entry.get())
                if price <= 0:
                    messagebox.showerror("Error", "Price must be greater than 0")
                    return
            except ValueError:
                messagebox.showerror("Error", "Invalid price")
                return

            # Check if item already exists
            existing_names = [v['name'] for v in self.data.menu_items.values()]
            if name in existing_names:
                messagebox.showerror("Error", f"Item '{name}' already exists")
                return

            self.data.add_menu_item(name, price)
            messagebox.showinfo("Success", f"'{name}' added to menu at Rs.{price:.2f}")
            add_window.destroy()

        tk.Button(add_window, text="Add Item", command=add_item,
                 bg="#2ecc71", fg="white", font=("Helvetica", 12, "bold"),
                 width=15, height=2).pack(pady=20)

    def remove_menu_item(self):
        """Remove menu item (Admin)"""
        remove_window = tk.Toplevel(self.root)
        remove_window.title("Remove Menu Item")
        remove_window.geometry("500x400")

        tk.Label(remove_window, text="➖ Remove Menu Item",
                font=("Helvetica", 18, "bold")).pack(pady=20)

        items = self.data.get_menu_items()

        if not items:
            messagebox.showinfo("Info", "No items in menu")
            remove_window.destroy()
            return

        listbox_frame = tk.Frame(remove_window)
        listbox_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        scrollbar = tk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        listbox = tk.Listbox(listbox_frame, yscrollcommand=scrollbar.set,
                             font=("Helvetica", 11))
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)

        item_dict = {}
        for item_id, name, price in items:
            display_text = f"{name} - Rs.{price:.2f}"
            listbox.insert(tk.END, display_text)
            item_dict[display_text] = (item_id, name)

        def remove_item():
            selection = listbox.curselection()
            if not selection:
                messagebox.showwarning("Warning", "Please select an item")
                return

            selected_text = listbox.get(selection[0])
            item_id, name = item_dict[selected_text]

            confirm = messagebox.askyesno("Confirm", f"Remove '{name}' from menu?")
            if confirm:
                self.data.remove_menu_item(item_id)
                messagebox.showinfo("Success", f"'{name}' removed from menu")
                remove_window.destroy()

        tk.Button(remove_window, text="Remove Selected", command=remove_item,
                 bg="#e74c3c", fg="white", font=("Helvetica", 12, "bold"),
                 width=15, height=2).pack(pady=10)

    def edit_item_price(self):
        """Edit menu item price (Admin)"""
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Item Price")
        edit_window.geometry("400x350")

        tk.Label(edit_window, text="✏️ Edit Item Price",
                font=("Helvetica", 18, "bold")).pack(pady=20)

        items = self.data.get_menu_items()

        if not items:
            messagebox.showinfo("Info", "No items in menu")
            edit_window.destroy()
            return

        tk.Label(edit_window, text="Select Item:", font=("Helvetica", 12)).pack(pady=10)
        item_names = [f"{name} (Current: Rs.{price:.2f})" for _, name, price in items]
        item_id_map = {f"{name} (Current: Rs.{price:.2f})": mid
                       for mid, name, price in items}

        item_var = tk.StringVar()
        item_dropdown = ttk.Combobox(edit_window, textvariable=item_var, values=item_names,
                                     font=("Helvetica", 11), state="readonly", width=30)
        item_dropdown.pack(pady=5)

        tk.Label(edit_window, text="New Price (Rs.):", font=("Helvetica", 12)).pack(pady=10)
        price_entry = tk.Entry(edit_window, font=("Helvetica", 12), width=25)
        price_entry.pack(pady=5)

        def update_price():
            selected = item_var.get()
            if not selected:
                messagebox.showwarning("Warning", "Please select an item")
                return

            try:
                new_price = float(price_entry.get())
                if new_price <= 0:
                    messagebox.showerror("Error", "Price must be greater than 0")
                    return
            except ValueError:
                messagebox.showerror("Error", "Invalid price")
                return

            item_id = item_id_map[selected]
            item_name = selected.split(" (Current:")[0]
            self.data.update_menu_price(item_id, new_price)

            messagebox.showinfo("Success",
                                f"{item_name} price updated to Rs.{new_price:.2f}")
            edit_window.destroy()

        tk.Button(edit_window, text="Update Price", command=update_price,
                 bg="#f39c12", fg="white", font=("Helvetica", 12, "bold"),
                 width=15, height=2).pack(pady=20)

    def view_all_orders(self):
        """View all orders (Admin)"""
        orders_window = tk.Toplevel(self.root)
        orders_window.title("All Orders")
        orders_window.geometry("900x500")

        tk.Label(orders_window, text="📦 All Orders",
                font=("Helvetica", 18, "bold")).pack(pady=10)

        tree_frame = tk.Frame(orders_window)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        tree = ttk.Treeview(tree_frame,
                            columns=("Order ID", "Student", "SAP", "Total", "Status", "Date"),
                            show="headings", height=15)
        tree.heading("Order ID", text="Order ID")
        tree.heading("Student", text="Student")
        tree.heading("SAP", text="SAP ID")
        tree.heading("Total", text="Total (Rs.)")
        tree.heading("Status", text="Status")
        tree.heading("Date", text="Date")
        tree.column("Order ID", width=80)
        tree.column("Student", width=150)
        tree.column("SAP", width=100)
        tree.column("Total", width=100)
        tree.column("Status", width=100)
        tree.column("Date", width=170)

        for order_id, sap, name, total, status, timestamp in self.data.get_all_orders():
            tree.insert("", tk.END,
                        values=(order_id, name, sap, f"Rs.{total:.2f}", status, timestamp))

        tree.pack(fill=tk.BOTH, expand=True)

        tk.Button(orders_window, text="Close", command=orders_window.destroy,
                 bg="#95a5a6", fg="white", font=("Helvetica", 10)).pack(pady=10)

    def update_order_status(self):
        """Update order status (Admin)"""
        update_window = tk.Toplevel(self.root)
        update_window.title("Update Order Status")
        update_window.geometry("500x400")

        tk.Label(update_window, text="🔄 Update Order Status",
                font=("Helvetica", 18, "bold")).pack(pady=20)

        orders = self.data.get_pending_orders()

        if not orders:
            messagebox.showinfo("Info", "No pending orders")
            update_window.destroy()
            return

        tk.Label(update_window, text="Select Order:", font=("Helvetica", 12)).pack(pady=10)
        order_texts = [f"Order #{oid} - {name} (Current: {status})"
                       for oid, name, status in orders]
        order_var = tk.StringVar()
        order_dropdown = ttk.Combobox(update_window, textvariable=order_var,
                                      values=order_texts,
                                      font=("Helvetica", 11), state="readonly", width=35)
        order_dropdown.pack(pady=5)

        tk.Label(update_window, text="New Status:", font=("Helvetica", 12)).pack(pady=10)
        status_var = tk.StringVar()
        statuses = ["Waiting", "Preparing", "Ready", "Delivered"]
        status_dropdown = ttk.Combobox(update_window, textvariable=status_var,
                                       values=statuses,
                                       font=("Helvetica", 11), state="readonly", width=20)
        status_dropdown.pack(pady=5)

        def update_status():
            selected_order = order_var.get()
            new_status = status_var.get()

            if not selected_order or not new_status:
                messagebox.showwarning("Warning", "Please select order and status")
                return

            order_id = int(selected_order.split("#")[1].split(" -")[0])

            order = self.data.orders.get(order_id)
            if not order:
                messagebox.showerror("Error", "Order not found")
                return

            student_sap = order['student_sap']
            old_status = order['status']

            self.data.update_order_status(order_id, new_status)

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            message = (f"Order #{order_id} status changed from "
                       f"{old_status} to {new_status}")

            if new_status == "Ready":
                message = (f"Order #{order_id} is READY for pickup! "
                           f"Please collect from counter.")
            elif new_status == "Delivered":
                message = f"Order #{order_id} has been delivered. Thank you!"

            self.data.add_notification(student_sap, order_id, message,
                                       new_status, timestamp)

            messagebox.showinfo("Success", f"Order #{order_id} updated to {new_status}")
            update_window.destroy()

        tk.Button(update_window, text="Update Status", command=update_status,
                 bg="#3498db", fg="white", font=("Helvetica", 12, "bold"),
                 width=15, height=2).pack(pady=30)

    def view_all_reviews(self):
        """View all reviews (Admin)"""
        reviews_window = tk.Toplevel(self.root)
        reviews_window.title("All Reviews")
        reviews_window.geometry("800x500")

        tk.Label(reviews_window, text="⭐ All Reviews",
                font=("Helvetica", 18, "bold")).pack(pady=10)

        tree_frame = tk.Frame(reviews_window)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        tree = ttk.Treeview(tree_frame,
                            columns=("Item", "Student", "Rating", "Comment", "Date"),
                            show="headings", height=15)
        tree.heading("Item", text="Item")
        tree.heading("Student", text="Student")
        tree.heading("Rating", text="Rating")
        tree.heading("Comment", text="Comment")
        tree.heading("Date", text="Date")
        tree.column("Item", width=150)
        tree.column("Student", width=150)
        tree.column("Rating", width=80)
        tree.column("Comment", width=200)
        tree.column("Date", width=150)

        for item_name, student_name, rating, comment, timestamp in self.data.get_all_reviews():
            comment_text = (comment[:30] + "..."
                            if comment and len(comment) > 30 else comment or "")
            tree.insert("", tk.END,
                        values=(item_name, student_name, f"{rating}/5",
                                comment_text, timestamp))

        tree.pack(fill=tk.BOTH, expand=True)

        tk.Button(reviews_window, text="Close", command=reviews_window.destroy,
                 bg="#95a5a6", fg="white", font=("Helvetica", 10)).pack(pady=10)

    def show_analytics(self):
        """Show analytics dashboard (Admin)"""
        analytics_window = tk.Toplevel(self.root)
        analytics_window.title("Analytics")
        analytics_window.geometry("600x400")

        tk.Label(analytics_window, text="📊 Analytics Dashboard",
                font=("Helvetica", 18, "bold")).pack(pady=20)

        btn_frame = tk.Frame(analytics_window)
        btn_frame.pack(expand=True)

        buttons = [
            ("📈 Revenue Analysis", self.plot_revenue),
            ("📊 Item Popularity", self.plot_popularity),
            ("⭐ Ratings Distribution", self.plot_ratings),
            ("📦 Order Status", self.plot_order_status),
            ("📋 Text Statistics", self.show_text_stats)
        ]

        for text, command in buttons:
            tk.Button(btn_frame, text=text, command=command,
                     bg="#3498db", fg="white", font=("Helvetica", 12, "bold"),
                     width=25, height=2).pack(pady=8)

    def plot_revenue(self):
        """Plot revenue chart"""
        data = self.data.get_daily_revenue()

        if not data:
            messagebox.showinfo("Info", "No revenue data available")
            return

        dates = [row[0] for row in data]
        revenues = [row[1] for row in data]

        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(dates, revenues, marker='o', linestyle='-', color='green',
                linewidth=2, markersize=8)
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Revenue (Rs.)', fontsize=12)
        ax.set_title('Daily Revenue Analysis', fontsize=14, fontweight='bold')
        plt.xticks(rotation=45)
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()

    def plot_popularity(self):
        """Plot item popularity"""
        data = self.data.get_item_popularity()

        if not data:
            messagebox.showinfo("Info", "No order data available")
            return

        items = [row[0] for row in data]
        quantities = [row[1] for row in data]

        fig, ax = plt.subplots(figsize=(10, 6))
        colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(items)))
        bars = ax.bar(items, quantities, color=colors, edgecolor='black', linewidth=1.2)
        ax.set_xlabel('Menu Items', fontsize=12)
        ax.set_ylabel('Quantity Sold', fontsize=12)
        ax.set_title('Item Popularity', fontsize=14, fontweight='bold')
        plt.xticks(rotation=45, ha='right')

        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}', ha='center', va='bottom', fontsize=10)

        plt.tight_layout()
        plt.show()

    def plot_ratings(self):
        """Plot ratings distribution"""
        data = self.data.get_item_avg_ratings()

        if not data:
            messagebox.showinfo("Info", "No review data available")
            return

        items = [row[0] for row in data]
        ratings = [row[1] for row in data]

        fig, ax = plt.subplots(figsize=(10, 6))
        colors = ['green' if r >= 4 else 'orange' if r >= 3 else 'red' for r in ratings]
        ax.barh(items, ratings, color=colors, edgecolor='black', linewidth=1.2)
        ax.set_xlabel('Average Rating (out of 5)', fontsize=12)
        ax.set_ylabel('Menu Items', fontsize=12)
        ax.set_title('Average Ratings by Item', fontsize=14, fontweight='bold')
        ax.set_xlim(0, 5)
        ax.grid(axis='x', alpha=0.3)

        for i, v in enumerate(ratings):
            ax.text(v + 0.1, i, f'{v:.1f}', va='center', fontsize=10)

        plt.tight_layout()
        plt.show()

    def plot_order_status(self):
        """Plot order status distribution"""
        data = self.data.get_order_status_counts()

        if not data:
            messagebox.showinfo("Info", "No order data available")
            return

        statuses = [row[0] for row in data]
        counts = [row[1] for row in data]

        color_map = {
            'Waiting': "#FF1E00",
            'Preparing': '#FFD700',
            'Ready': '#90EE90',
            'Delivered': '#32CD32'
        }
        colors = [color_map.get(status, '#808080') for status in statuses]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

        explode = [0.05 if status == 'Delivered' else 0 for status in statuses]
        ax1.pie(counts, labels=statuses, autopct='%1.1f%%', colors=colors,
                explode=explode, shadow=True, startangle=90)
        ax1.set_title('Order Status Distribution (Percentage)',
                      fontsize=12, fontweight='bold')

        bars = ax2.bar(statuses, counts, color=colors, edgecolor='black', linewidth=1.2)
        ax2.set_xlabel('Order Status', fontsize=11)
        ax2.set_ylabel('Number of Orders', fontsize=11)
        ax2.set_title('Order Status Distribution (Count)',
                      fontsize=12, fontweight='bold')
        ax2.grid(axis='y', alpha=0.3)

        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom', fontsize=10)

        plt.tight_layout()
        plt.show()

    def show_text_stats(self):
        """Show text-based statistics"""
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Statistics")
        stats_window.geometry("600x500")

        tk.Label(stats_window, text="📋 Statistics",
                font=("Helvetica", 18, "bold")).pack(pady=10)

        text_frame = tk.Frame(stats_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        text_widget = tk.Text(text_frame, wrap=tk.WORD, yscrollcommand=scrollbar.set,
                             font=("Courier", 10))
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_widget.yview)

        # Revenue Analytics
        revenues = self.data.get_all_order_totals()

        text_widget.insert(tk.END, "="*60 + "\n")
        text_widget.insert(tk.END, "REVENUE ANALYTICS\n")
        text_widget.insert(tk.END, "="*60 + "\n\n")

        if revenues:
            revenue_array = np.array(revenues)
            text_widget.insert(tk.END,
                               f"Total Revenue: Rs.{np.sum(revenue_array):.2f}\n")
            text_widget.insert(tk.END,
                               f"Average Order Value: Rs.{np.mean(revenue_array):.2f}\n")
            text_widget.insert(tk.END,
                               f"Median Order Value: Rs.{np.median(revenue_array):.2f}\n")
            text_widget.insert(tk.END,
                               f"Min Order: Rs.{np.min(revenue_array):.2f}\n")
            text_widget.insert(tk.END,
                               f"Max Order: Rs.{np.max(revenue_array):.2f}\n\n")
        else:
            text_widget.insert(tk.END, "No revenue data available.\n\n")

        # Item Popularity
        item_data = self.data.get_item_popularity()

        text_widget.insert(tk.END, "="*60 + "\n")
        text_widget.insert(tk.END, "ITEM POPULARITY (Top 5)\n")
        text_widget.insert(tk.END, "="*60 + "\n\n")

        if item_data:
            for i, (item_name, qty) in enumerate(item_data[:5], 1):
                text_widget.insert(tk.END, f"{i}. {item_name}: {qty} units\n")
            text_widget.insert(tk.END, "\n")
        else:
            text_widget.insert(tk.END, "No order data available.\n\n")

        # Ratings Analytics
        rating_data = self.data.get_item_rating_details()

        text_widget.insert(tk.END, "="*60 + "\n")
        text_widget.insert(tk.END, "RATINGS ANALYTICS\n")
        text_widget.insert(tk.END, "="*60 + "\n\n")

        if rating_data:
            for item_name, avg_rating, review_count in rating_data:
                text_widget.insert(
                    tk.END,
                    f"{item_name}: {avg_rating:.1f}/5.0 ({review_count} reviews)\n"
                )
        else:
            text_widget.insert(tk.END, "No review data available.\n")

        text_widget.config(state=tk.DISABLED)

        tk.Button(stats_window, text="Close", command=stats_window.destroy,
                 bg="#95a5a6", fg="white", font=("Helvetica", 10)).pack(pady=10)

    def logout(self):
        """Logout current user"""
        confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if confirm:
            self.current_user = None
            self.show_login_screen()

# Entry point
def main():
    root = tk.Tk()
    app = CanteenGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()