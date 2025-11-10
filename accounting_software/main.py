# main.py - Complete Accounting Software with Advanced Features
import sys
import os
import sqlite3
from datetime import datetime, timedelta

# === IMPORTS MUST BE AT THE TOP ===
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
from modules.export import ExportSystem
from modules.currency import CurrencySystem
from modules.tax import TaxSystem
from modules.barcode import BarcodeSystem
from modules.email_system import EmailSystem

# Add the current directory to Python path
def get_base_path():
    """Get the base path for the application"""
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        return os.path.dirname(sys.executable)
    else:
        # Running as script
        return os.path.dirname(os.path.abspath(__file__))

class AccountingSoftware:
    def __init__(self):
        # Get the correct base path
        base_path = get_base_path()
        db_directory = os.path.join(base_path, "database")
        
        # Create database directory if it doesn't exist
        os.makedirs(db_directory, exist_ok=True)
        
        db_path = os.path.join(db_directory, "accounting.db")
        
        print(f"Database path: {db_path}")  # Debug info
        
        # Initialize all systems with the correct db_path
        self.db_path = db_path
        self.db = Database(db_path)
        self.security = Security(db_path)
        self.inventory = Inventory(db_path)
        self.sales = Sales(db_path)
        self.invoicing = Invoicing(db_path)
        self.purchases = Purchases(db_path)
        self.receipts = Receipts(db_path)
        self.estimates = Estimates(db_path)
        self.reports = FinancialReports(db_path)
        self.backup = BackupSystem(db_path)
        
        # Advanced features systems
        self.export = ExportSystem(db_path)
        self.currency = CurrencySystem(db_path)
        self.tax = TaxSystem(db_path)
        self.barcode = BarcodeSystem(db_path)
        self.email = EmailSystem(db_path)
    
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
        print("10. Advanced Features")
        
        # Admin-only options
        if self.security.current_user['role'] == 'admin':
            print("11. User Management")
            print("12. Audit Log")
            print("13. Logout & Exit")
        else:
            print("11. Logout & Exit")
        print("="*50)
    
    def get_db_connection(self):
        """Helper method to get database connection"""
        return sqlite3.connect(self.db_path)
    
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
    
    # ===== PURCHASE MANAGEMENT =====
    
    def purchase_menu(self):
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
        suppliers = self.purchases.get_suppliers()
        print("\n--- All Suppliers ---")
        if suppliers:
            for supplier in suppliers:
                print(f"ID: {supplier[0]}, Name: {supplier[1]}, Contact: {supplier[2]}, Email: {supplier[3]}, Phone: {supplier[4]}")
        else:
            print("No suppliers found.")

    def view_purchase_orders(self):
        purchases = self.purchases.get_purchases()
        print("\n--- All Purchase Orders ---")
        if purchases:
            for purchase in purchases:
                print(f"PO ID: {purchase[0]}, Date: {purchase[2]}, Supplier: {purchase[6]}, Amount: ${purchase[3]:.2f}, Status: {purchase[5]}")
        else:
            print("No purchase orders found.")

    def view_purchase_order_details(self):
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

    # ===== RECEIPT MANAGEMENT =====
    
    def receipt_menu(self):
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
        receipts = self.receipts.get_all_receipts()
        print("\n--- All Receipts ---")
        if receipts:
            for receipt in receipts:
                print(f"Receipt ID: {receipt[0]}, Number: {receipt[2]}, Date: {receipt[3]}, Amount: ${receipt[4]:.2f}, Customer: {receipt[8]}")
        else:
            print("No receipts found.")

    def view_receipts_by_invoice(self):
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
    
    # ===== INVOICING =====
    
    def invoicing_menu(self):
        while True:
            print("\n--- Invoicing ---")
            print("1. Generate Invoice for Sale")
            print("2. View Invoice Details")
            print("3. View All Invoices")
            print("4. View Unpaid Invoices")
            print("5. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.generate_invoice()
            elif choice == "2":
                self.view_invoice_details()
            elif choice == "3":
                self.view_all_invoices()
            elif choice == "4":
                self.view_unpaid_invoices()
            elif choice == "5":
                break
            else:
                print("❌ Invalid option!")

    def generate_invoice(self):
        print("\n--- Generate Invoice ---")
        try:
            sale_id = int(input("Sale ID: "))
            due_days = int(input("Due in how many days? (default 30): ") or 30)
            
            invoice_id = self.invoicing.generate_invoice(sale_id, due_days)
            if invoice_id:
                # Log the action
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="INVOICE_GENERATED",
                    table_name="invoices",
                    record_id=invoice_id,
                    new_values=f"Sale ID: {sale_id}"
                )
                print("✅ Invoice generated successfully!")
        except ValueError:
            print("❌ Error: Please enter valid numbers!")

    def view_invoice_details(self):
        print("\n--- View Invoice Details ---")
        try:
            invoice_id = int(input("Invoice ID: "))
            invoice = self.invoicing.get_invoice_details(invoice_id)
            
            if invoice:
                print(f"\nInvoice Details:")
                print(f"Invoice Number: {invoice[2]}")
                print(f"Date: {invoice[3]}")
                print(f"Due Date: {invoice[4]}")
                print(f"Total Amount: ${invoice[5]:.2f}")
                print(f"Status: {invoice[7]}")
                print(f"Customer: {invoice[8]}")
            else:
                print("❌ Invoice not found!")
        except ValueError:
            print("❌ Error: Please enter valid numbers!")

    def view_all_invoices(self):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT i.*, c.name as customer_name 
            FROM invoices i
            JOIN sales s ON i.sale_id = s.sale_id
            JOIN customers c ON s.customer_id = c.customer_id
            ORDER BY i.invoice_date DESC
        ''')
        invoices = cursor.fetchall()
        conn.close()
        
        print("\n--- All Invoices ---")
        if invoices:
            for invoice in invoices:
                print(f"Invoice ID: {invoice[0]}, Number: {invoice[2]}, Customer: {invoice[8]}, Amount: ${invoice[5]:.2f}, Status: {invoice[7]}")
        else:
            print("No invoices found.")

    def view_unpaid_invoices(self):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT i.*, c.name as customer_name 
            FROM invoices i
            JOIN sales s ON i.sale_id = s.sale_id
            JOIN customers c ON s.customer_id = c.customer_id
            WHERE i.status IN ('unpaid', 'partially_paid')
            ORDER BY i.due_date
        ''')
        invoices = cursor.fetchall()
        conn.close()
        
        print("\n--- Unpaid/Partially Paid Invoices ---")
        if invoices:
            for invoice in invoices:
                print(f"Invoice ID: {invoice[0]}, Number: {invoice[2]}, Customer: {invoice[8]}, Amount: ${invoice[5]:.2f}, Due: {invoice[4]}")
        else:
            print("No unpaid invoices found.")
    
    # ===== ESTIMATES/QUOTATIONS =====
    
    def estimates_menu(self):
        while True:
            print("\n--- Estimates/Quotations ---")
            print("1. Create New Estimate")
            print("2. View Estimate Details")
            print("3. View All Estimates")
            print("4. Convert Estimate to Sale")
            print("5. Update Estimate Status")
            print("6. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.create_estimate()
            elif choice == "2":
                self.view_estimate_details()
            elif choice == "3":
                self.view_all_estimates()
            elif choice == "4":
                self.convert_estimate_to_sale()
            elif choice == "5":
                self.update_estimate_status()
            elif choice == "6":
                break
            else:
                print("❌ Invalid option!")

    def create_estimate(self):
        print("\n--- Create New Estimate ---")
        try:
            # Show customers
            customers = self.get_customers()
            if not customers:
                print("❌ No customers found. Please add customers first in System Setup.")
                return
            
            print("\nAvailable Customers:")
            for customer in customers:
                print(f"ID: {customer[0]}, Name: {customer[1]}")
            
            customer_id = int(input("Select Customer ID: "))
            expiry_days = int(input("Estimate valid for how many days? (default 30): ") or 30)
            notes = input("Notes (optional): ")
            
            # Show products
            products = self.inventory.get_all_products()
            if not products:
                print("❌ No products available. Please add products first.")
                return
            
            print("\nAvailable Products:")
            for product in products:
                print(f"ID: {product[0]}, Name: {product[1]}, Price: ${product[5]:.2f}")
            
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
                estimate_id = self.estimates.create_estimate(customer_id, items, expiry_days, notes)
                if estimate_id:
                    # Log the action
                    self.security.log_audit_event(
                        user_id=self.security.current_user['user_id'],
                        action="ESTIMATE_CREATED",
                        table_name="estimates",
                        record_id=estimate_id,
                        new_values=f"Customer ID: {customer_id}, Items: {len(items)}"
                    )
                    print("✅ Estimate created successfully!")
        except ValueError:
            print("❌ Error: Please enter valid numbers!")

    def view_estimate_details(self):
        print("\n--- View Estimate Details ---")
        try:
            estimate_id = int(input("Estimate ID: "))
            estimate = self.estimates.get_estimate_details(estimate_id)
            
            if estimate:
                print(f"\n--- Estimate #{estimate[0]} Details ---")
                print(f"Estimate Number: {estimate[2]}")
                print(f"Date: {estimate[3]}")
                print(f"Expiry Date: {estimate[4]}")
                print(f"Total Amount: ${estimate[5]:.2f}")
                print(f"Status: {estimate[6]}")
                print(f"Customer: {estimate[7]}")
                print(f"Customer Email: {estimate[8]}")
                print(f"Customer Phone: {estimate[9]}")
                if estimate[11]:  # notes
                    print(f"Notes: {estimate[11]}")
                
                # Show estimate items
                items = self.estimates.get_estimate_items(estimate_id)
                if items:
                    print(f"\nItems:")
                    total_amount = 0
                    for item in items:
                        item_total = item[3] * item[4]
                        print(f"  - {item[6]} (SKU: {item[8]}): {item[3]} x ${item[4]:.2f} = ${item_total:.2f}")
                        total_amount += item_total
                    print(f"Total: ${total_amount:.2f}")
            else:
                print("❌ Estimate not found!")
        except ValueError:
            print("❌ Error: Please enter valid numbers!")

    def view_all_estimates(self):
        print("\n--- View All Estimates ---")
        print("Filter by status (draft/sent/accepted/rejected/converted) or press Enter for all:")
        status_filter = input("Status filter: ").lower() or None
        
        if status_filter and status_filter not in ['draft', 'sent', 'accepted', 'rejected', 'converted']:
            print("❌ Invalid status! Showing all estimates.")
            status_filter = None
        
        estimates = self.estimates.get_all_estimates(status=status_filter)
        
        if estimates:
            print(f"\n{'ID':<5} {'Number':<15} {'Date':<12} {'Customer':<20} {'Amount':<10} {'Status':<12}")
            print("-" * 80)
            for estimate in estimates:
                print(f"{estimate[0]:<5} {estimate[2]:<15} {estimate[3]:<12} {estimate[8]:<20} ${estimate[5]:<9.2f} {estimate[6]:<12}")
        else:
            print("No estimates found.")

    def convert_estimate_to_sale(self):
        print("\n--- Convert Estimate to Sale ---")
        try:
            estimate_id = int(input("Estimate ID to convert: "))
            
            # Show estimate details first
            estimate = self.estimates.get_estimate_details(estimate_id)
            if not estimate:
                print("❌ Estimate not found!")
                return
            
            print(f"\nEstimate Details:")
            print(f"Customer: {estimate[7]}")
            print(f"Total Amount: ${estimate[5]:.2f}")
            print(f"Status: {estimate[6]}")
            
            confirm = input(f"\nConvert this estimate to a sale? (y/n): ").lower()
            if confirm == 'y':
                sale_id = self.estimates.convert_estimate_to_sale(estimate_id)
                if sale_id:
                    # Log the action
                    self.security.log_audit_event(
                        user_id=self.security.current_user['user_id'],
                        action="ESTIMATE_CONVERTED",
                        table_name="estimates",
                        record_id=estimate_id,
                        new_values=f"Converted to Sale ID: {sale_id}"
                    )
        except ValueError:
            print("❌ Error: Please enter valid numbers!")

    def update_estimate_status(self):
        print("\n--- Update Estimate Status ---")
        try:
            estimate_id = int(input("Estimate ID: "))
            print("Available statuses: draft, sent, accepted, rejected, converted")
            new_status = input("New Status: ").lower()
            
            if new_status not in ['draft', 'sent', 'accepted', 'rejected', 'converted']:
                print("❌ Invalid status!")
                return
            
            if self.estimates.update_estimate_status(estimate_id, new_status):
                # Log the action
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="ESTIMATE_STATUS_UPDATED",
                    table_name="estimates",
                    record_id=estimate_id,
                    new_values=f"New status: {new_status}"
                )
        except ValueError:
            print("❌ Error: Please enter valid numbers!")
    
    # ===== FINANCIAL REPORTS =====
    
    def reports_menu(self):
        while True:
            print("\n--- Financial Reports ---")
            print("1. Profit & Loss Statement")
            print("2. Balance Sheet")
            print("3. Cash Flow Statement")
            print("4. Sales Analysis Report")
            print("5. Inventory Valuation Report")
            print("6. Customer Aging Report")
            print("7. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.profit_loss_report()
            elif choice == "2":
                self.balance_sheet_report()
            elif choice == "3":
                self.cash_flow_report()
            elif choice == "4":
                self.sales_analysis_report()
            elif choice == "5":
                self.inventory_valuation_report()
            elif choice == "6":
                self.customer_aging_report()
            elif choice == "7":
                break
            else:
                print("❌ Invalid option!")

    def profit_loss_report(self):
        print("\n--- Profit & Loss Statement ---")
        try:
            start_date = input("Start Date (YYYY-MM-DD): ")
            end_date = input("End Date (YYYY-MM-DD): ")
            
            report = self.reports.profit_loss_statement(start_date, end_date)
            if report:
                print(f"\n📊 PROFIT & LOSS STATEMENT")
                print(f"Period: {report['period']}")
                print("=" * 60)
                
                # Revenue
                print(f"\nREVENUE:")
                print(f"  {report['revenue']['description']}: ${report['revenue']['total']:,.2f}")
                
                # Cost of Goods Sold
                print(f"\nCOST OF GOODS SOLD:")
                print(f"  {report['cogs']['description']}: ${report['cogs']['total']:,.2f}")
                
                # Gross Profit
                print(f"\nGROSS PROFIT:")
                print(f"  {report['gross_profit']['description']}: ${report['gross_profit']['total']:,.2f}")
                print(f"  Gross Margin: {report['gross_profit']['margin_percentage']:.1f}%")
                
                # Operating Expenses
                print(f"\nOPERATING EXPENSES:")
                print(f"  {report['operating_expenses']['description']}: ${report['operating_expenses']['total']:,.2f}")
                
                # Operating Income
                print(f"\nOPERATING INCOME:")
                print(f"  {report['operating_income']['description']}: ${report['operating_income']['total']:,.2f}")
                print(f"  Operating Margin: {report['operating_income']['margin_percentage']:.1f}%")
                
                # Net Income
                print(f"\nNET INCOME:")
                print(f"  {report['net_income']['description']}: ${report['net_income']['total']:,.2f}")
                print(f"  Net Margin: {report['net_income']['margin_percentage']:.1f}%")
                
                # Log the report generation
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="P_L_REPORT_GENERATED",
                    new_values=f"Period: {report['period']}"
                )
            else:
                print("❌ Error generating Profit & Loss statement!")
        except Exception as e:
            print(f"❌ Error: {e}")

    def balance_sheet_report(self):
        print("\n--- Balance Sheet ---")
        try:
            as_of_date = input("As of Date (YYYY-MM-DD): ")
            
            report = self.reports.balance_sheet(as_of_date)
            if report:
                print(f"\n📈 BALANCE SHEET")
                print(f"As of: {report['as_of_date']}")
                print("=" * 60)
                
                # Assets
                print(f"\nASSETS")
                print(f"  Current Assets:")
                print(f"    Cash: ${report['assets']['current_assets']['cash']:,.2f}")
                print(f"    Accounts Receivable: ${report['assets']['current_assets']['accounts_receivable']:,.2f}")
                print(f"    Inventory: ${report['assets']['current_assets']['inventory']:,.2f}")
                print(f"    Total Current Assets: ${report['assets']['current_assets']['total_current_assets']:,.2f}")
                print(f"  Fixed Assets: ${report['assets']['fixed_assets']:,.2f}")
                print(f"  TOTAL ASSETS: ${report['assets']['total_assets']:,.2f}")
                
                # Liabilities
                print(f"\nLIABILITIES")
                print(f"  Accounts Payable: ${report['liabilities']['accounts_payable']:,.2f}")
                print(f"  TOTAL LIABILITIES: ${report['liabilities']['total_liabilities']:,.2f}")
                
                # Equity
                print(f"\nEQUITY")
                print(f"  Retained Earnings: ${report['equity']['retained_earnings']:,.2f}")
                print(f"  TOTAL EQUITY: ${report['equity']['total_equity']:,.2f}")
                
                # Accounting Equation
                print(f"\nACCOUNTING EQUATION CHECK:")
                equation_status = "✅ BALANCED" if report['accounting_equation_holds'] else "❌ NOT BALANCED"
                print(f"  Assets = Liabilities + Equity: {equation_status}")
                print(f"  ${report['assets']['total_assets']:,.2f} = ${report['liabilities']['total_liabilities']:,.2f} + ${report['equity']['total_equity']:,.2f}")
                
                # Log the report generation
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="BALANCE_SHEET_GENERATED",
                    new_values=f"As of: {report['as_of_date']}"
                )
            else:
                print("❌ Error generating Balance Sheet!")
        except Exception as e:
            print(f"❌ Error: {e}")

    def cash_flow_report(self):
        print("\n--- Cash Flow Statement ---")
        try:
            start_date = input("Start Date (YYYY-MM-DD): ")
            end_date = input("End Date (YYYY-MM-DD): ")
            
            report = self.reports.cash_flow_statement(start_date, end_date)
            if report:
                print(f"\n💵 CASH FLOW STATEMENT")
                print(f"Period: {report['period']}")
                print("=" * 60)
                
                # Operating Activities
                print(f"\nCASH FLOW FROM OPERATING ACTIVITIES")
                print(f"  Cash received from customers: ${report['operating_activities']['cash_from_customers']:,.2f}")
                print(f"  Cash paid to suppliers: ${report['operating_activities']['cash_to_suppliers']:,.2f}")
                print(f"  Net cash from operating activities: ${report['operating_activities']['net_cash_operating']:,.2f}")
                
                # Investing Activities
                print(f"\nCASH FLOW FROM INVESTING ACTIVITIES")
                print(f"  Net cash from investing activities: ${report['investing_activities']['net_cash_investing']:,.2f}")
                
                # Financing Activities
                print(f"\nCASH FLOW FROM FINANCING ACTIVITIES")
                print(f"  Net cash from financing activities: ${report['financing_activities']['net_cash_financing']:,.2f}")
                
                # Net Change
                print(f"\nNET CHANGE IN CASH")
                print(f"  Net increase/(decrease) in cash: ${report['net_cash_flow']:,.2f}")
                
                # Cash Balances
                print(f"\nCASH BALANCES")
                print(f"  Beginning cash balance: ${report['beginning_cash']:,.2f}")
                print(f"  Ending cash balance: ${report['ending_cash']:,.2f}")
                
                # Log the report generation
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="CASH_FLOW_REPORT_GENERATED",
                    new_values=f"Period: {report['period']}"
                )
            else:
                print("❌ Error generating Cash Flow Statement!")
        except Exception as e:
            print(f"❌ Error: {e}")

    def sales_analysis_report(self):
        print("\n--- Sales Analysis Report ---")
        try:
            start_date = input("Start Date (YYYY-MM-DD): ")
            end_date = input("End Date (YYYY-MM-DD): ")
            
            report = self.reports.sales_report(start_date, end_date)
            if report:
                print(f"\n📈 SALES ANALYSIS REPORT")
                print(f"Period: {report['period']}")
                print("=" * 60)
                
                # Summary
                summary = report['summary']
                print(f"\nSUMMARY")
                print(f"  Total Sales: {summary['total_sales']}")
                print(f"  Total Revenue: ${summary['total_revenue']:,.2f}")
                print(f"  Average Sale Value: ${summary['average_sale']:,.2f}")
                
                # Sales by Customer
                if report['sales_by_customer']:
                    print(f"\nTOP CUSTOMERS")
                    print(f"{'Customer':<20} {'Sales Count':<12} {'Total Spent':<12}")
                    print("-" * 50)
                    for customer in report['sales_by_customer'][:10]:  # Top 10
                        print(f"{customer[0]:<20} {customer[1]:<12} ${customer[2]:<11,.2f}")
                
                # Top Products
                if report['top_products']:
                    print(f"\nTOP SELLING PRODUCTS")
                    print(f"{'Product':<20} {'Qty Sold':<10} {'Revenue':<12} {'Profit':<12}")
                    print("-" * 60)
                    for product in report['top_products']:
                        print(f"{product[0]:<20} {product[1]:<10} ${product[2]:<11,.2f} ${product[4]:<11,.2f}")
                
                # Log the report generation
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="SALES_ANALYSIS_GENERATED",
                    new_values=f"Period: {report['period']}"
                )
            else:
                print("❌ Error generating Sales Analysis Report!")
        except Exception as e:
            print(f"❌ Error: {e}")

    def inventory_valuation_report(self):
        print("\n--- Inventory Valuation Report ---")
        try:
            report = self.reports.inventory_valuation_report()
            if report:
                print(f"\n📦 INVENTORY VALUATION REPORT")
                print(f"Generated: {datetime.now().date()}")
                print("=" * 80)
                
                # Summary
                summary = report['summary']
                print(f"\nSUMMARY")
                print(f"  Total Items: {summary['total_items']}")
                print(f"  Total Cost Value: ${summary['total_cost_value']:,.2f}")
                print(f"  Total Retail Value: ${summary['total_retail_value']:,.2f}")
                print(f"  Low Stock Items: {summary['low_stock_count']}")
                
                # Detailed Inventory
                if report['inventory_items']:
                    print(f"\nDETAILED INVENTORY")
                    print(f"{'ID':<5} {'Name':<20} {'Qty':<8} {'Cost':<10} {'Retail':<10} {'Cost Value':<12} {'Retail Value':<12}")
                    print("-" * 90)
                    for item in report['inventory_items'][:20]:  # Show first 20 items
                        print(f"{item[0]:<5} {item[1]:<20} {item[3]:<8} ${item[4]:<9.2f} ${item[5]:<9.2f} ${item[6]:<11,.2f} ${item[7]:<11,.2f}")
                    
                    if len(report['inventory_items']) > 20:
                        print(f"... and {len(report['inventory_items']) - 20} more items")
                
                # Log the report generation
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="INVENTORY_VALUATION_GENERATED"
                )
            else:
                print("❌ Error generating Inventory Valuation Report!")
        except Exception as e:
            print(f"❌ Error: {e}")

    def customer_aging_report(self):
        print("\n--- Customer Aging Report ---")
        try:
            report = self.reports.customer_aging_report()
            if report:
                print(f"\n👥 CUSTOMER AGING REPORT")
                print(f"Generated: {report['report_date']}")
                print("=" * 80)
                
                # Aging Summary
                if report['aging_summary']:
                    print(f"\nAGING SUMMARY")
                    print(f"{'Category':<12} {'Invoice Count':<15} {'Amount Due':<12}")
                    print("-" * 45)
                    total_due = 0
                    for category in report['aging_summary']:
                        print(f"{category[0]:<12} {category[1]:<15} ${category[2]:<11,.2f}")
                        total_due += category[2]
                    print(f"{'TOTAL':<12} {'':<15} ${total_due:,.2f}")
                
                # Aging Details
                if report['aging_details']:
                    print(f"\nAGING DETAILS")
                    print(f"{'Customer':<20} {'Invoice':<12} {'Due Date':<12} {'Amount Due':<12} {'Status':<12}")
                    print("-" * 75)
                    for detail in report['aging_details']:
                        print(f"{detail[1]:<20} {detail[4]:<12} {detail[6]:<12} ${detail[8]:<11,.2f} {detail[9]:<12}")
                
                # Log the report generation
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="CUSTOMER_AGING_GENERATED"
                )
            else:
                print("❌ Error generating Customer Aging Report!")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    # ===== SYSTEM SETUP =====
    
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
    
    # ===== BACKUP & RESTORE =====
    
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
    
    # ===== ADVANCED FEATURES =====
    
    def advanced_features_menu(self):
        """Advanced features and system configuration"""
        while True:
            print("\n--- Advanced Features ---")
            print("1. Data Export & Reporting")
            print("2. Multi-Currency Management")
            print("3. Tax Configuration")
            print("4. Barcode Management")
            print("5. Email System Setup")
            print("6. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.data_export_menu()
            elif choice == "2":
                self.currency_management_menu()
            elif choice == "3":
                self.tax_management_menu()
            elif choice == "4":
                self.barcode_management_menu()
            elif choice == "5":
                self.email_configuration_menu()
            elif choice == "6":
                break
            else:
                print("❌ Invalid option!")

    # ===== DATA EXPORT & REPORTING =====
    
    def data_export_menu(self):
        """Data export and reporting system"""
        while True:
            print("\n--- Data Export & Reporting ---")
            print("1. Export Products to CSV")
            print("2. Export Customers to CSV")
            print("3. Export Sales to CSV")
            print("4. Export Product Catalog")
            print("5. Export Profit & Loss Report")
            print("6. Export Sales Analysis Report")
            print("7. Export Invoice to Text")
            print("8. Back to Advanced Features")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.export.export_to_csv("products")
            elif choice == "2":
                self.export.export_to_csv("customers")
            elif choice == "3":
                self.export.export_to_csv("sales")
            elif choice == "4":
                self.export.export_products_catalog()
            elif choice == "5":
                self.export_profit_loss_report()
            elif choice == "6":
                self.export_sales_analysis_report()
            elif choice == "7":
                self.export_invoice_to_text()
            elif choice == "8":
                break
            else:
                print("❌ Invalid option!")

    def export_profit_loss_report(self):
        """Export Profit & Loss report to CSV"""
        print("\n--- Export Profit & Loss Report ---")
        try:
            start_date = input("Start Date (YYYY-MM-DD): ")
            end_date = input("End Date (YYYY-MM-DD): ")
            
            filename = self.export.export_financial_report("profit_loss", start_date, end_date)
            if filename:
                # Log the export
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="P_L_REPORT_EXPORTED",
                    new_values=f"Period: {start_date} to {end_date}, File: {filename}"
                )
        except Exception as e:
            print(f"❌ Error: {e}")

    def export_sales_analysis_report(self):
        """Export Sales Analysis report to CSV"""
        print("\n--- Export Sales Analysis Report ---")
        try:
            start_date = input("Start Date (YYYY-MM-DD): ")
            end_date = input("End Date (YYYY-MM-DD): ")
            
            filename = self.export.export_financial_report("sales", start_date, end_date)
            if filename:
                # Log the export
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="SALES_REPORT_EXPORTED",
                    new_values=f"Period: {start_date} to {end_date}, File: {filename}"
                )
        except Exception as e:
            print(f"❌ Error: {e}")

    def export_invoice_to_text(self):
        """Export invoice to formatted text file"""
        print("\n--- Export Invoice to Text ---")
        try:
            invoice_id = int(input("Invoice ID: "))
            
            filename = self.export.export_invoice_to_text(invoice_id)
            if filename:
                # Log the export
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="INVOICE_EXPORTED",
                    table_name="invoices",
                    record_id=invoice_id,
                    new_values=f"File: {filename}"
                )
        except ValueError:
            print("❌ Error: Please enter a valid Invoice ID!")

    # ===== MULTI-CURRENCY MANAGEMENT =====
    
    def currency_management_menu(self):
        """Multi-currency management system"""
        while True:
            print("\n--- Multi-Currency Management ---")
            print("1. View All Currencies")
            print("2. Update Exchange Rates")
            print("3. Set Base Currency")
            print("4. Currency Converter")
            print("5. Back to Advanced Features")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.view_currencies()
            elif choice == "2":
                self.update_exchange_rates()
            elif choice == "3":
                self.set_base_currency()
            elif choice == "4":
                self.currency_converter()
            elif choice == "5":
                break
            else:
                print("❌ Invalid option!")

    def view_currencies(self):
        """View all available currencies"""
        currencies = self.currency.get_currencies()
        print("\n--- Available Currencies ---")
        if currencies:
            print(f"{'Code':<6} {'Name':<20} {'Exchange Rate':<15}")
            print("-" * 60)
            for currency in currencies:
                print(f"{currency[0]:<6} {currency[1]:<20} {currency[2]:<15.4f}")
            print(f"\nBase Currency: {self.currency.base_currency}")
        else:
            print("No currencies found.")

    def update_exchange_rates(self):
        """Update exchange rates"""
        print("\n--- Update Exchange Rates ---")
        confirm = input("This will update all exchange rates. Continue? (y/n): ").lower()
        if confirm == 'y':
            self.currency.update_exchange_rates()
            # Log the action
            self.security.log_audit_event(
                user_id=self.security.current_user['user_id'],
                action="EXCHANGE_RATES_UPDATED"
            )

    def set_base_currency(self):
        """Set the base currency"""
        print("\n--- Set Base Currency ---")
        currencies = self.currency.get_currencies()
        
        if currencies:
            print("Available currencies:")
            for currency in currencies:
                print(f"  {currency[0]} - {currency[1]}")
            
            currency_code = input("Enter currency code: ").upper()
            
            if self.currency.set_base_currency(currency_code):
                # Log the action
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="BASE_CURRENCY_CHANGED",
                    new_values=f"New base currency: {currency_code}"
                )
        else:
            print("No currencies available.")

    def currency_converter(self):
        """Currency conversion tool"""
        print("\n--- Currency Converter ---")
        try:
            amount = float(input("Amount to convert: "))
            from_currency = input("From Currency (code): ").upper()
            to_currency = input("To Currency (code): ").upper()
            
            converted_amount = self.currency.convert_amount(amount, from_currency, to_currency)
            print(f"💱 {amount} {from_currency} = {converted_amount} {to_currency}")
        except ValueError:
            print("❌ Error: Please enter valid numbers!")

    # ===== TAX CONFIGURATION =====
    
    def tax_management_menu(self):
        """Tax configuration and management"""
        while True:
            print("\n--- Tax Management ---")
            print("1. View Tax Rates")
            print("2. Add New Tax Rate")
            print("3. Apply Tax to Sale")
            print("4. Calculate Tax Amount")
            print("5. Back to Advanced Features")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.view_tax_rates()
            elif choice == "2":
                self.add_tax_rate()
            elif choice == "3":
                self.apply_tax_to_sale()
            elif choice == "4":
                self.calculate_tax_amount()
            elif choice == "5":
                break
            else:
                print("❌ Invalid option!")

    def view_tax_rates(self):
        """View all tax rates"""
        tax_rates = self.tax.get_tax_rates()
        print("\n--- Tax Rates ---")
        if tax_rates:
            print(f"{'ID':<4} {'Name':<15} {'Rate':<8} {'Description'}")
            print("-" * 50)
            for tax in tax_rates:
                print(f"{tax[0]:<4} {tax[1]:<15} {tax[2]:<7}% {tax[3]}")
        else:
            print("No tax rates found.")

    def add_tax_rate(self):
        """Add a new tax rate"""
        print("\n--- Add New Tax Rate ---")
        try:
            tax_name = input("Tax Name: ")
            tax_rate = float(input("Tax Rate (%): "))
            tax_type = input("Tax Type (sales/purchase): ").lower()
            description = input("Description: ")
            
            tax_id = self.tax.add_tax_rate(tax_name, tax_rate, tax_type, description)
            if tax_id:
                # Log the action
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="TAX_RATE_ADDED",
                    table_name="tax_rates",
                    record_id=tax_id,
                    new_values=f"Name: {tax_name}, Rate: {tax_rate}%"
                )
        except ValueError:
            print("❌ Error: Please enter valid numbers!")

    def apply_tax_to_sale(self):
        """Apply tax to an existing sale"""
        print("\n--- Apply Tax to Sale ---")
        try:
            sale_id = int(input("Sale ID: "))
            
            # Show available tax rates
            tax_rates = self.tax.get_tax_rates()
            if not tax_rates:
                print("❌ No tax rates configured!")
                return
            
            print("\nAvailable Tax Rates:")
            for tax in tax_rates:
                print(f"ID: {tax[0]}, Name: {tax[1]}, Rate: {tax[2]}%")
            
            tax_rate_id = int(input("Select Tax Rate ID: "))
            
            if self.tax.apply_tax_to_sale(sale_id, tax_rate_id):
                # Log the action
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="TAX_APPLIED_TO_SALE",
                    table_name="sales",
                    record_id=sale_id,
                    new_values=f"Tax Rate ID: {tax_rate_id}"
                )
        except ValueError:
            print("❌ Error: Please enter valid numbers!")

    def calculate_tax_amount(self):
        """Calculate tax amount for a given value"""
        print("\n--- Calculate Tax Amount ---")
        try:
            amount = float(input("Amount: "))
            
            # Show available tax rates
            tax_rates = self.tax.get_tax_rates()
            if not tax_rates:
                print("❌ No tax rates configured!")
                return
            
            print("\nAvailable Tax Rates:")
            for tax in tax_rates:
                print(f"ID: {tax[0]}, Name: {tax[1]}, Rate: {tax[2]}%")
            
            tax_rate_id = int(input("Select Tax Rate ID: "))
            
            tax_amount = self.tax.calculate_tax(amount, tax_rate_id)
            total_amount = amount + tax_amount
            
            print(f"\n💸 Tax Calculation:")
            print(f"Subtotal: ${amount:,.2f}")
            print(f"Tax Amount: ${tax_amount:,.2f}")
            print(f"Total: ${total_amount:,.2f}")
        except ValueError:
            print("❌ Error: Please enter valid numbers!")

    # ===== BARCODE MANAGEMENT =====
    
    def barcode_management_menu(self):
        """Barcode management system"""
        while True:
            print("\n--- Barcode Management ---")
            print("1. Assign Barcode to Product")
            print("2. Find Product by Barcode")
            print("3. Bulk Assign Barcodes")
            print("4. View Products Without Barcodes")
            print("5. Back to Advanced Features")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.assign_barcode_to_product()
            elif choice == "2":
                self.find_product_by_barcode()
            elif choice == "3":
                self.bulk_assign_barcodes()
            elif choice == "4":
                self.view_products_without_barcodes()
            elif choice == "5":
                break
            else:
                print("❌ Invalid option!")

    def assign_barcode_to_product(self):
        """Assign barcode to a specific product"""
        print("\n--- Assign Barcode to Product ---")
        try:
            product_id = int(input("Product ID: "))
            
            barcode = self.barcode.assign_barcode_to_product(product_id)
            if barcode:
                # Log the action
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="BARCODE_ASSIGNED",
                    table_name="products",
                    record_id=product_id,
                    new_values=f"Barcode: {barcode}"
                )
        except ValueError:
            print("❌ Error: Please enter a valid Product ID!")

    def find_product_by_barcode(self):
        """Find product using barcode"""
        print("\n--- Find Product by Barcode ---")
        barcode = input("Enter Barcode: ")
        
        product = self.barcode.find_product_by_barcode(barcode)
        if product:
            print(f"\n✅ Product Found:")
            print(f"ID: {product['product_id']}")
            print(f"Name: {product['name']}")
            print(f"Description: {product['description']}")
            print(f"Price: ${product['price']:.2f}")
            print(f"Stock: {product['quantity']}")
        else:
            print("❌ Product not found!")

    def bulk_assign_barcodes(self):
        """Assign barcodes to all products without barcodes"""
        print("\n--- Bulk Assign Barcodes ---")
        confirm = input("This will assign barcodes to all products without barcodes. Continue? (y/n): ").lower()
        if confirm == 'y':
            self.barcode.bulk_assign_barcodes()
            # Log the action
            self.security.log_audit_event(
                user_id=self.security.current_user['user_id'],
                action="BULK_BARCODES_ASSIGNED"
            )

    def view_products_without_barcodes(self):
        """View products that don't have barcodes"""
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT product_id, name, sku 
            FROM products 
            WHERE barcode IS NULL 
            ORDER BY name
        ''')
        
        products = cursor.fetchall()
        conn.close()
        
        print("\n--- Products Without Barcodes ---")
        if products:
            for product in products:
                print(f"ID: {product[0]}, Name: {product[1]}, SKU: {product[2]}")
            print(f"\nTotal: {len(products)} products without barcodes")
        else:
            print("✅ All products have barcodes!")

    # ===== EMAIL CONFIGURATION =====
    
    def email_configuration_menu(self):
        """Email system configuration"""
        while True:
            print("\n--- Email System Configuration ---")
            print("1. Configure Email Settings")
            print("2. Test Email Configuration")
            print("3. Send Invoice via Email")
            print("4. View Current Configuration")
            print("5. Back to Advanced Features")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.configure_email_settings()
            elif choice == "2":
                self.test_email_configuration()
            elif choice == "3":
                self.send_invoice_email()
            elif choice == "4":
                self.view_email_configuration()
            elif choice == "5":
                break
            else:
                print("❌ Invalid option!")

    def configure_email_settings(self):
        """Configure email system settings"""
        print("\n--- Configure Email Settings ---")
        print("Note: For Gmail, use smtp.gmail.com and port 587")
        print("      You may need to enable 'App Passwords' in your Google account")
        
        smtp_server = input("SMTP Server: ")
        smtp_port = int(input("SMTP Port: "))
        email_address = input("Email Address: ")
        email_password = input("Email Password: ")
        
        if self.email.configure_email(smtp_server, smtp_port, email_address, email_password):
            # Log the action
            self.security.log_audit_event(
                user_id=self.security.current_user['user_id'],
                action="EMAIL_CONFIGURED",
                new_values=f"Email: {email_address}, Server: {smtp_server}"
            )

    def test_email_configuration(self):
        """Test email configuration"""
        print("\n--- Test Email Configuration ---")
        if self.email.test_email_configuration():
            # Log the action
            self.security.log_audit_event(
                user_id=self.security.current_user['user_id'],
                action="EMAIL_CONFIG_TESTED",
                new_values="Test passed"
            )

    def send_invoice_email(self):
        """Send invoice via email"""
        print("\n--- Send Invoice via Email ---")
        try:
            invoice_id = int(input("Invoice ID: "))
            recipient_email = input("Recipient Email: ")
            
            if self.email.send_invoice_email(invoice_id, recipient_email):
                # Log the action
                self.security.log_audit_event(
                    user_id=self.security.current_user['user_id'],
                    action="INVOICE_EMAIL_SENT",
                    table_name="invoices",
                    record_id=invoice_id,
                    new_values=f"Recipient: {recipient_email}"
                )
        except ValueError:
            print("❌ Error: Please enter a valid Invoice ID!")

    def view_email_configuration(self):
        """View current email configuration"""
        print("\n--- Current Email Configuration ---")
        if self.email.is_configured():
            print("✅ Email system is configured")
            print(f"SMTP Server: {self.email.smtp_server}")
            print(f"SMTP Port: {self.email.smtp_port}")
            print(f"Email Address: {self.email.email_address}")
            # Don't display password for security
        else:
            print("❌ Email system is not configured")
    
    # ===== MAIN APPLICATION RUNNER =====
    
    def run(self):
        print("Welcome to Advanced Accounting Software!")
        
        # Login required
        if not self.login():
            return
        
        # Auto backup on startup
        try:
            self.backup.auto_backup()
        except Exception as e:
            print(f"Note: Auto backup skipped ({e})")
        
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
            elif choice == "10":
                self.advanced_features_menu()
            elif choice == "11" and self.security.current_user['role'] == 'admin':
                self.user_management_menu()
            elif choice == "12" and self.security.current_user['role'] == 'admin':
                self.view_audit_log()
            elif (choice == "13" and self.security.current_user['role'] == 'admin') or \
                 (choice == "11" and self.security.current_user['role'] != 'admin'):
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
    app = AccountingSoftware()
    app.run()