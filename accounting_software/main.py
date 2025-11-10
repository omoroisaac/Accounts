# main_secure.py
import sys
import os
import sqlite3
from datetime import datetime, timedelta

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.database import Database
from modules.inventory import Inventory
from modules.sales import Sales
from modules.invoicing import Invoicing
from modules.purchases import Purchases
from modules.receipts import Receipts
from modules.estimates import Estimates
from modules.reports import FinancialReports
from modules.backup import BackupSystem
from modules.security import Security

class SecureAccountingSoftware:
    def __init__(self):
        self.db = Database()
        self.security = Security("database/accounting.db")
        self.inventory = Inventory("database/accounting.db")
        self.sales = Sales("database/accounting.db")
        self.invoicing = Invoicing("database/accounting.db")
        self.purchases = Purchases("database/accounting.db")
        self.receipts = Receipts("database/accounting.db")
        self.estimates = Estimates("database/accounting.db")
        self.reports = FinancialReports("database/accounting.db")
        self.backup = BackupSystem("database/accounting.db")
    
    def login(self):
        """User login system"""
        print("\n" + "="*50)
        print("           ACCOUNTING SOFTWARE LOGIN")
        print("="*50)
        
        attempts = 0
        while attempts < 3:
            username = input("Username: ")
            password = input("Password: ")
            
            user = self.security.authenticate_user(username, password)
            if user:
                self.security.current_user = user
                return True
            
            attempts += 1
            print(f"Login failed. Attempts remaining: {3 - attempts}")
        
        print("Too many failed attempts. Exiting.")
        return False
    
    def display_main_menu(self):
        print("\n" + "="*50)
        print(f"    ACCOUNTING SOFTWARE - Welcome, {self.security.current_user['full_name']}!")
        print("="*50)
        print("1. Inventory Management")
        print("2. Sales Management")
        print("3. Purchase Management")
        print("4. Invoicing")
        print("5. Receipt Management")
        print("6. Estimates/Quotations")
        print("7. Financial Reports")
        print("8. System Setup")
        print("9. Backup & Restore")
        
        # Admin-only options
        if self.security.current_user['role'] == 'admin':
            print("10. User Management")
            print("11. Audit Log")
            print("12. Logout & Exit")
        else:
            print("10. Logout & Exit")
        print("="*50)
    
    def get_db_connection(self):
        """Helper method to get database connection"""
        return sqlite3.connect("database/accounting.db")
    
    # ===== SECURE WRAPPER METHODS =====
    
    def secure_add_product(self, *args, **kwargs):
        """Secure wrapper for add_product with audit logging"""
        result = self.inventory.add_product(*args, **kwargs)
        if result:
            self.security.log_audit_event(
                user_id=self.security.current_user['user_id'],
                action="PRODUCT_ADDED",
                table_name="products",
                record_id=result,
                new_values=f"Product ID: {result}"
            )
        return result
    
    def secure_create_sale(self, *args, **kwargs):
        """Secure wrapper for create_sale with audit logging"""
        result = self.sales.create_sale(*args, **kwargs)
        if result:
            self.security.log_audit_event(
                user_id=self.security.current_user['user_id'],
                action="SALE_CREATED",
                table_name="sales",
                record_id=result,
                new_values=f"Sale ID: {result}"
            )
        return result
    
    # ===== INVENTORY MANAGEMENT =====
    
    def inventory_menu(self):
        while True:
            print("\n--- Inventory Management ---")
            print("1. Add Product")
            print("2. View All Products")
            print("3. Check Low Stock")
            print("4. Update Stock")
            print("5. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.add_product()
            elif choice == "2":
                self.view_products()
            elif choice == "3":
                self.check_low_stock()
            elif choice == "4":
                self.update_stock()
            elif choice == "5":
                break
            else:
                print("Invalid option!")
    
    def add_product(self):
        print("\n--- Add New Product ---")
        try:
            name = input("Product Name: ")
            description = input("Description: ")
            sku = input("SKU: ")
            cost_price = float(input("Cost Price: "))
            selling_price = float(input("Selling Price: "))
            quantity = int(input("Initial Quantity: "))
            min_stock = int(input("Minimum Stock Level: "))
            category = input("Category: ")
            
            self.secure_add_product(name, description, sku, cost_price, selling_price, quantity, min_stock, category)
        except ValueError:
            print("Error: Please enter valid numbers for price and quantity!")
    
    def view_products(self):
        products = self.inventory.get_all_products()
        print("\n--- All Products ---")
        if products:
            for product in products:
                print(f"ID: {product[0]}, Name: {product[1]}, Qty: {product[6]}, Cost: ${product[4]:.2f}, Price: ${product[5]:.2f}")
        else:
            print("No products found.")
    
    def check_low_stock(self):
        low_stock = self.inventory.get_low_stock_items()
        print("\n--- Low Stock Items ---")
        if low_stock:
            for item in low_stock:
                print(f"ID: {item[0]}, Name: {item[1]}, Current: {item[2]}, Minimum: {item[3]}")
        else:
            print("No low stock items found.")
    
    def update_stock(self):
        print("\n--- Update Stock ---")
        try:
            product_id = int(input("Product ID: "))
            quantity = int(input("New Quantity: "))
            self.inventory.update_stock(product_id, quantity, "set")
            
            # Log the stock update
            self.security.log_audit_event(
                user_id=self.security.current_user['user_id'],
                action="STOCK_UPDATED",
                table_name="products",
                record_id=product_id,
                new_values=f"New quantity: {quantity}"
            )
        except ValueError:
            print("Error: Please enter valid numbers!")
    
    # ===== SALES MANAGEMENT =====
    
    def sales_menu(self):
        while True:
            print("\n--- Sales Management ---")
            print("1. Create New Sale")
            print("2. View All Sales")
            print("3. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.create_sale()
            elif choice == "2":
                self.view_sales()
            elif choice == "3":
                break
            else:
                print("Invalid option!")
    
    def create_sale(self):
        print("\n--- Create New Sale ---")
        try:
            # Show customers
            customers = self.get_customers()
            if not customers:
                print("No customers found. Please add customers first in System Setup.")
                return
            
            print("\nAvailable Customers:")
            for customer in customers:
                print(f"ID: {customer[0]}, Name: {customer[1]}")
            
            customer_id = int(input("Select Customer ID: "))
            
            # Show products
            products = self.inventory.get_all_products()
            if not products:
                print("No products available. Please add products first.")
                return
            
            print("\nAvailable Products:")
            for product in products:
                print(f"ID: {product[0]}, Name: {product[1]}, Price: ${product[5]:.2f}, Stock: {product[6]}")
            
            items = []
            while True:
                try:
                    product_id = int(input("Product ID (0 to finish): "))
                    if product_id == 0:
                        break
                    quantity = int(input("Quantity: "))
                    
                    # Get product price
                    conn = self.get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute('SELECT selling_price FROM products WHERE product_id = ?', (product_id,))
                    result = cursor.fetchone()
                    conn.close()
                    
                    if result:
                        unit_price = result[0]
                        items.append({
                            'product_id': product_id,
                            'quantity': quantity,
                            'unit_price': unit_price
                        })
                        print(f"Added: {quantity} units of product {product_id}")
                    else:
                        print("Product not found!")
                except ValueError:
                    print("Please enter valid numbers!")
            
            if items:
                sale_id = self.secure_create_sale(customer_id, items)
                if sale_id:
                    # Automatically generate invoice
                    generate_invoice = input("Generate invoice for this sale? (y/n): ").lower()
                    if generate_invoice == 'y':
                        invoice_id = self.invoicing.generate_invoice(sale_id)
                        if invoice_id:
                            self.security.log_audit_event(
                                user_id=self.security.current_user['user_id'],
                                action="INVOICE_GENERATED",
                                table_name="invoices",
                                record_id=invoice_id,
                                new_values=f"Invoice for Sale ID: {sale_id}"
                            )
        except ValueError:
            print("Error: Please enter valid numbers!")
    
    def view_sales(self):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.sale_id, s.sale_date, c.name, s.total_amount 
            FROM sales s 
            JOIN customers c ON s.customer_id = c.customer_id 
            ORDER BY s.sale_date DESC
        ''')
        sales = cursor.fetchall()
        conn.close()
        
        print("\n--- All Sales ---")
        if sales:
            for sale in sales:
                print(f"Sale ID: {sale[0]}, Date: {sale[1]}, Customer: {sale[2]}, Amount: ${sale[3]:.2f}")
        else:
            print("No sales found.")
    
    # ===== USER MANAGEMENT (ADMIN ONLY) =====
    
    def user_management_menu(self):
        if self.security.current_user['role'] != 'admin':
            print("❌ Access denied. Administrator privileges required.")
            return
        
        while True:
            print("\n--- User Management ---")
            print("1. Create User")
            print("2. List Users")
            print("3. Change User Role")
            print("4. Deactivate User")
            print("5. View Audit Log")
            print("6. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.create_user()
            elif choice == "2":
                self.list_users()
            elif choice == "3":
                self.change_user_role()
            elif choice == "4":
                self.deactivate_user()
            elif choice == "5":
                self.view_audit_log()
            elif choice == "6":
                break
            else:
                print("Invalid option!")
    
    def create_user(self):
        print("\n--- Create New User ---")
        username = input("Username: ")
        password = input("Password: ")
        full_name = input("Full Name: ")
        role = input("Role (user/admin): ").lower()
        
        if role not in ['user', 'admin']:
            role = 'user'
        
        self.security.create_user(username, password, full_name, role)
    
    def list_users(self):
        users = self.security.list_users()
        print("\n--- All Users ---")
        if users:
            for user in users:
                status = "Active" if user[4] else "Inactive"
                last_login = user[6] if user[6] else "Never"
                print(f"ID: {user[0]}, Username: {user[1]}, Name: {user[2]}, Role: {user[3]}, Status: {status}, Last Login: {last_login}")
        else:
            print("No users found.")
    
    def change_user_role(self):
        print("\n--- Change User Role ---")
        username = input("Username: ")
        new_role = input("New Role (user/admin): ").lower()
        
        if new_role not in ['user', 'admin']:
            print("Invalid role. Must be 'user' or 'admin'")
            return
        
        self.security.change_user_role(username, new_role)
    
    def deactivate_user(self):
        print("\n--- Deactivate User ---")
        username = input("Username: ")
        confirm = input(f"Are you sure you want to deactivate user '{username}'? (y/n): ").lower()
        if confirm == 'y':
            self.security.deactivate_user(username)
    
    def view_audit_log(self):
        print("\n--- Audit Log ---")
        logs = self.security.get_audit_log(limit=20)
        if logs:
            for log in logs:
                print(f"{log[0]} - {log[1]} - {log[2]} - Table: {log[3]} - Record: {log[4]}")
                if log[5] or log[6]:
                    if log[5]:
                        print(f"  Old: {log[5]}")
                    if log[6]:
                        print(f"  New: {log[6]}")
        else:
            print("No audit log entries found.")
    
    # ===== EXISTING METHODS =====
    
    def setup_menu(self):
        while True:
            print("\n--- System Setup ---")
            print("1. Add Customer")
            print("2. View Customers")
            print("3. Initialize Sample Data")
            print("4. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.add_customer()
            elif choice == "2":
                self.view_customers()
            elif choice == "3":
                self.initialize_sample_data()
            elif choice == "4":
                break
            else:
                print("Invalid option!")
    
    def add_customer(self):
        print("\n--- Add New Customer ---")
        name = input("Customer Name: ")
        email = input("Email: ")
        phone = input("Phone: ")
        address = input("Address: ")
        tax_id = input("Tax ID (optional): ") or None
        
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO customers (name, email, phone, address, tax_id)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, email, phone, address, tax_id))
            
            customer_id = cursor.lastrowid
            conn.commit()
            
            # Log the action
            self.security.log_audit_event(
                user_id=self.security.current_user['user_id'],
                action="CUSTOMER_ADDED",
                table_name="customers",
                record_id=customer_id,
                new_values=f"Customer: {name}"
            )
            
            print(f"Customer added successfully! Customer ID: {customer_id}")
        except Exception as e:
            print(f"Error adding customer: {e}")
        finally:
            conn.close()
    
    def view_customers(self):
        customers = self.get_customers()
        print("\n--- All Customers ---")
        if customers:
            for customer in customers:
                print(f"ID: {customer[0]}, Name: {customer[1]}, Email: {customer[2]}, Phone: {customer[3]}")
        else:
            print("No customers found.")
    
    def get_customers(self):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT customer_id, name, email, phone FROM customers ORDER BY name')
        customers = cursor.fetchall()
        conn.close()
        return customers
    
    def initialize_sample_data(self):
        print("\n--- Initializing Sample Data ---")
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        try:
            # Add sample customers
            sample_customers = [
                ("John Doe", "john@example.com", "555-0101", "123 Main St", "TAX001"),
                ("Jane Smith", "jane@example.com", "555-0102", "456 Oak Ave", "TAX002"),
                ("Acme Corp", "info@acme.com", "555-0103", "789 Business Blvd", "TAX003")
            ]
            
            for customer in sample_customers:
                cursor.execute('''
                    INSERT OR IGNORE INTO customers (name, email, phone, address, tax_id)
                    VALUES (?, ?, ?, ?, ?)
                ''', customer)
            
            # Add sample suppliers
            sample_suppliers = [
                ("Global Supplies Inc", "Mike Johnson", "mike@globalsupplies.com", "555-0201", "321 Supplier St"),
                ("Quality Goods Co", "Sarah Wilson", "sarah@qualitygoods.com", "555-0202", "654 Vendor Ave")
            ]
            
            for supplier in sample_suppliers:
                cursor.execute('''
                    INSERT OR IGNORE INTO suppliers (name, contact_person, email, phone, address)
                    VALUES (?, ?, ?, ?, ?)
                ''', supplier)
            
            # Add sample products
            sample_products = [
                ("Laptop", "High-performance laptop", "LAP001", 800.00, 1200.00, 10, 2, "Electronics"),
                ("Mouse", "Wireless mouse", "MOU001", 15.00, 25.00, 50, 10, "Electronics"),
                ("Notebook", "A4 size notebook", "NOTE001", 2.00, 5.00, 100, 20, "Stationery"),
                ("Pen", "Ballpoint pen", "PEN001", 0.50, 1.50, 200, 50, "Stationery")
            ]
            
            for product in sample_products:
                cursor.execute('''
                    INSERT OR IGNORE INTO products (name, description, sku, cost_price, selling_price, quantity, min_stock_level, category)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', product)
            
            conn.commit()
            print("Sample data initialized successfully!")
            print("- 3 customers added")
            print("- 2 suppliers added")
            print("- 4 products added")
            
        except Exception as e:
            print(f"Error initializing sample data: {e}")
        finally:
            conn.close()
    
    def backup_menu(self):
        while True:
            print("\n--- Backup & Restore ---")
            print("1. Create Backup")
            print("2. List Backups")
            print("3. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                backup_file = self.backup.create_backup()
                if backup_file:
                    self.security.log_audit_event(
                        user_id=self.security.current_user['user_id'],
                        action="BACKUP_CREATED",
                        new_values=f"Backup file: {backup_file}"
                    )
            elif choice == "2":
                backups = self.backup.list_backups()
                print("\nAvailable Backups:")
                for backup in backups:
                    print(f"  {backup[0]} - {backup[1]}")
            elif choice == "3":
                break
            else:
                print("Invalid option!")
    
    # ===== COMPLETE PURCHASE MANAGEMENT =====
    
    def purchase_menu(self):
        """Enhanced purchase management menu"""
        while True:
            print("\n--- Purchase Management ---")
            print("1. Add Supplier")
            print("2. Create Purchase Order")
            print("3. View Suppliers")
            print("4. View Purchase Orders")
            print("5. View Purchase Order Details")
            print("6. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.add_supplier()
            elif choice == "2":
                self.create_purchase_order()
            elif choice == "3":
                self.view_suppliers()
            elif choice == "4":
                self.view_purchase_orders()
            elif choice == "5":
                self.view_purchase_order_details()
            elif choice == "6":
                break
            else:
                print("❌ Invalid option!")

    def add_supplier(self):
        """Add a new supplier"""
        print("\n--- Add New Supplier ---")
        name = input("Supplier Name: ")
        contact_person = input("Contact Person: ")
        email = input("Email: ")
        phone = input("Phone: ")
        address = input("Address: ")
        
        supplier_id = self.purchases.add_supplier(name, contact_person, email, phone, address)
        if supplier_id:
            # Log the action
            self.security.log_audit_event(
                user_id=self.security.current_user['user_id'],
                action="SUPPLIER_ADDED",
                table_name="suppliers",
                record_id=supplier_id,
                new_values=f"Supplier: {name}"
            )

    def create_purchase_order(self):
        """Create a new purchase order"""
        print("\n--- Create Purchase Order ---")
        try:
            suppliers = self.purchases.get_suppliers()
            if not suppliers:
                print("❌ No suppliers found. Please add suppliers first.")
                return
            
            print("\nAvailable Suppliers:")
            for supplier in suppliers:
                print(f"ID: {supplier[0]}, Name: {supplier[1]}, Contact: {supplier[2]}")
            
            supplier_id = int(input("\nSelect Supplier ID: "))
            reference_number = input("Reference Number (optional): ") or None
            
            products = self.inventory.get_all_products()
            print("\nAvailable Products:")
            for product in products:
                print(f"ID: {product[0]}, Name: {product[1]}, Current Stock: {product[6]}")
            
            items = []
            while True:
                try:
                    product_id = int(input("\nProduct ID (0 to finish): "))
                    if product_id == 0:
                        break
                    
                    # Check if product exists
                    product_exists = any(product[0] == product_id for product in products)
                    if not product_exists:
                        print("❌ Product not found!")
                        continue
                    
                    quantity = int(input("Quantity: "))
                    unit_price = float(input("Unit Price: "))
                    
                    items.append({
                        'product_id': product_id,
                        'quantity': quantity,
                        'unit_price': unit_price
                    })
                    print(f"✅ Added: {quantity} units of product ID {product_id}")
                except ValueError:
                    print("❌ Please enter valid numbers!")
            
            if items:
                purchase_id = self.purchases.create_purchase(supplier_id, items, reference_number)
                if purchase_id:
                    # Log the action
                    self.security.log_audit_event(
                        user_id=self.security.current_user['user_id'],
                        action="PURCHASE_ORDER_CREATED",
                        table_name="purchases",
                        record_id=purchase_id,
                        new_values=f"Supplier ID: {supplier_id}, Items: {len(items)}"
                    )
        except ValueError:
            print("❌ Error: Please enter valid numbers!")

    def view_suppliers(self):
        """View all suppliers"""
        suppliers = self.purchases.get_suppliers()
        print("\n--- All Suppliers ---")
        if suppliers:
            for supplier in suppliers:
                print(f"ID: {supplier[0]}, Name: {supplier[1]}, Contact: {supplier[2]}, Email: {supplier[3]}, Phone: {supplier[4]}")
        else:
            print("No suppliers found.")

    def view_purchase_orders(self):
        """View all purchase orders"""
        purchases = self.purchases.get_purchases()
        print("\n--- All Purchase Orders ---")
        if purchases:
            for purchase in purchases:
                print(f"PO ID: {purchase[0]}, Date: {purchase[2]}, Supplier: {purchase[6]}, Amount: ${purchase[3]:.2f}, Status: {purchase[5]}")
        else:
            print("No purchase orders found.")

    def view_purchase_order_details(self):
        """View details of a specific purchase order"""
        try:
            purchase_id = int(input("Enter Purchase Order ID: "))
            purchase_items = self.purchases.get_purchase_items(purchase_id)
            
            if not purchase_items:
                print("❌ Purchase order not found or has no items!")
                return
            
            print(f"\n--- Purchase Order #{purchase_id} Details ---")
            total_amount = 0
            for item in purchase_items:
                print(f"Product: {item[6]}, Quantity: {item[3]}, Unit Price: ${item[4]:.2f}, Total: ${item[5]:.2f}")
                total_amount += item[5]
            
            print(f"Total Purchase Amount: ${total_amount:.2f}")
        except ValueError:
            print("❌ Please enter a valid Purchase Order ID!")

    # ===== COMPLETE RECEIPT MANAGEMENT =====
    
    def receipt_menu(self):
        """Enhanced receipt management menu"""
        while True:
            print("\n--- Receipt Management ---")
            print("1. Generate Receipt")
            print("2. View Receipt Details")
            print("3. View All Receipts")
            print("4. View Receipts by Invoice")
            print("5. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.generate_receipt()
            elif choice == "2":
                self.view_receipt_details()
            elif choice == "3":
                self.view_all_receipts()
            elif choice == "4":
                self.view_receipts_by_invoice()
            elif choice == "5":
                break
            else:
                print("❌ Invalid option!")

    def generate_receipt(self):
        """Generate a receipt for an invoice"""
        print("\n--- Generate Receipt ---")
        try:
            invoice_id = int(input("Invoice ID: "))
            amount_paid = float(input("Amount Paid: "))
            payment_method = input("Payment Method (Cash/Card/Transfer): ") or "Cash"
            
            receipt_id = self.receipts.generate_receipt(invoice_id, amount_paid, payment_method)
            if receipt_id:
                # Log the action
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="RECEIPT_GENERATED",
                    table_name="receipts",
                    record_id=receipt_id,
                    new_values=f"Invoice ID: {invoice_id}, Amount: {amount_paid}, Method: {payment_method}"
                )
        except ValueError:
            print("❌ Error: Please enter valid numbers!")

    def view_receipt_details(self):
        """View details of a specific receipt"""
        print("\n--- View Receipt Details ---")
        try:
            receipt_id = int(input("Receipt ID: "))
            receipt = self.receipts.get_receipt_details(receipt_id)
            
            if receipt:
                print(f"\nReceipt Details:")
                print(f"Receipt Number: {receipt[2]}")
                print(f"Date: {receipt[3]}")
                print(f"Amount Paid: ${receipt[4]:.2f}")
                print(f"Payment Method: {receipt[5]}")
                print(f"Invoice Number: {receipt[6]}")
                print(f"Total Invoice Amount: ${receipt[7]:.2f}")
                print(f"Customer: {receipt[8]}")
            else:
                print("❌ Receipt not found!")
        except ValueError:
            print("❌ Error: Please enter valid numbers!")

    def view_all_receipts(self):
        """View all receipts"""
        receipts = self.receipts.get_all_receipts()
        print("\n--- All Receipts ---")
        if receipts:
            for receipt in receipts:
                print(f"Receipt ID: {receipt[0]}, Number: {receipt[2]}, Date: {receipt[3]}, Amount: ${receipt[4]:.2f}, Customer: {receipt[8]}")
        else:
            print("No receipts found.")

    def view_receipts_by_invoice(self):
        """View all receipts for a specific invoice"""
        print("\n--- View Receipts by Invoice ---")
        try:
            invoice_id = int(input("Invoice ID: "))
            receipts = self.receipts.get_receipts_by_invoice(invoice_id)
            
            if receipts:
                print(f"\nReceipts for Invoice #{invoice_id}:")
                total_paid = 0
                for receipt in receipts:
                    print(f"Receipt ID: {receipt[0]}, Number: {receipt[2]}, Date: {receipt[3]}, Amount: ${receipt[4]:.2f}, Method: {receipt[5]}")
                    total_paid += receipt[4]
                print(f"Total Paid: ${total_paid:.2f}")
            else:
                print("❌ No receipts found for this invoice!")
        except ValueError:
            print("❌ Error: Please enter valid numbers!")
    
    # ===== PLACEHOLDER METHODS FOR OTHER MENUS =====
    
    def invoicing_menu(self):
        print("\n--- Invoicing ---")
        print("Feature coming soon! Create sales first, then generate invoices.")
    
    def estimates_menu(self):
        print("\n--- Estimates/Quotations ---")
        print("Feature coming soon!")
    
    def reports_menu(self):
        print("\n--- Financial Reports ---")
        print("Feature coming soon!")
    
    def run(self):
        print("Welcome to Secure Accounting Software!")
        
        # Login required
        if not self.login():
            return
        
        # Auto backup on startup
        self.backup.auto_backup()
        
        while True:
            self.display_main_menu()
            choice = input("Select option: ")
            
            # Log menu access
            self.security.log_audit_event(
                user_id=self.security.current_user['user_id'],
                action=f"MENU_ACCESS_{choice}"
            )
            
            if choice == "1":
                self.inventory_menu()
            elif choice == "2":
                self.sales_menu()
            elif choice == "3":
                self.purchase_menu()
            elif choice == "4":
                self.invoicing_menu()
            elif choice == "5":
                self.receipt_menu()
            elif choice == "6":
                self.estimates_menu()
            elif choice == "7":
                self.reports_menu()
            elif choice == "8":
                self.setup_menu()
            elif choice == "9":
                self.backup_menu()
            elif choice == "10" and self.security.current_user['role'] == 'admin':
                self.user_management_menu()
            elif choice == "11" and self.security.current_user['role'] == 'admin':
                self.view_audit_log()
            elif (choice == "12" and self.security.current_user['role'] == 'admin') or \
                 (choice == "10" and self.security.current_user['role'] != 'admin'):
                # Log logout
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="LOGOUT"
                )
                print(f"\nThank you for using Accounting Software, {self.security.current_user['full_name']}! Goodbye!")
                break
            else:
                print("Invalid option! Please try again.")

if __name__ == "__main__":
    app = SecureAccountingSoftware()
    app.run()