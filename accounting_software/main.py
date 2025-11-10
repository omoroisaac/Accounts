# main.py
import sys
import os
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

class AccountingSoftware:
    def __init__(self):
        self.db = Database()
        self.inventory = Inventory("database/accounting.db")
        self.sales = Sales("database/accounting.db")
        self.invoicing = Invoicing("database/accounting.db")
        self.purchases = Purchases("database/accounting.db")
        self.receipts = Receipts("database/accounting.db")
        self.estimates = Estimates("database/accounting.db")
        self.reports = FinancialReports("database/accounting.db")
    
    def display_menu(self):
        print("\n" + "="*50)
        print("          ACCOUNTING SOFTWARE")
        print("="*50)
        print("1. Inventory Management")
        print("2. Sales Management")
        print("3. Purchase Management")
        print("4. Invoicing")
        print("5. Receipt Management")
        print("6. Estimates/Quotations")
        print("7. Financial Reports")
        print("8. System Setup")
        print("9. Exit")
        print("="*50)
    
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
            
            self.inventory.add_product(name, description, sku, cost_price, selling_price, quantity, min_stock, category)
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
            
            if items:
                sale_id = self.sales.create_sale(customer_id, items)
                if sale_id:
                    # Automatically generate invoice
                    generate_invoice = input("Generate invoice for this sale? (y/n): ").lower()
                    if generate_invoice == 'y':
                        self.invoicing.generate_invoice(sale_id)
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
            print("5. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.add_supplier()
            elif choice == "2":
                self.create_purchase_order()
            elif choice == "3":
                self.view_suppliers()
            elif choice == "4":
                self.view_purchases()
            elif choice == "5":
                break
            else:
                print("Invalid option!")
    
    def add_supplier(self):
        print("\n--- Add New Supplier ---")
        name = input("Supplier Name: ")
        contact_person = input("Contact Person: ")
        email = input("Email: ")
        phone = input("Phone: ")
        address = input("Address: ")
        
        self.purchases.add_supplier(name, contact_person, email, phone, address)
    
    def create_purchase_order(self):
        print("\n--- Create Purchase Order ---")
        try:
            suppliers = self.purchases.get_suppliers()
            if not suppliers:
                print("No suppliers found. Please add suppliers first.")
                return
            
            print("\nAvailable Suppliers:")
            for supplier in suppliers:
                print(f"ID: {supplier[0]}, Name: {supplier[1]}")
            
            supplier_id = int(input("Select Supplier ID: "))
            reference_number = input("Reference Number (optional): ") or None
            
            products = self.inventory.get_all_products()
            print("\nAvailable Products:")
            for product in products:
                print(f"ID: {product[0]}, Name: {product[1]}, Cost: ${product[4]:.2f}")
            
            items = []
            while True:
                product_id = int(input("Product ID (0 to finish): "))
                if product_id == 0:
                    break
                quantity = int(input("Quantity: "))
                unit_price = float(input("Unit Price: "))
                
                items.append({
                    'product_id': product_id,
                    'quantity': quantity,
                    'unit_price': unit_price
                })
                print(f"Added: {quantity} units of product {product_id}")
            
            if items:
                self.purchases.create_purchase(supplier_id, items, reference_number)
        except ValueError:
            print("Error: Please enter valid numbers!")
    
    def view_suppliers(self):
        suppliers = self.purchases.get_suppliers()
        print("\n--- All Suppliers ---")
        if suppliers:
            for supplier in suppliers:
                print(f"ID: {supplier[0]}, Name: {supplier[1]}, Contact: {supplier[2]}, Phone: {supplier[4]}")
        else:
            print("No suppliers found.")
    
    def view_purchases(self):
        purchases = self.purchases.get_purchases()
        print("\n--- All Purchase Orders ---")
        if purchases:
            for purchase in purchases:
                print(f"PO ID: {purchase[0]}, Date: {purchase[2]}, Supplier: {purchase[6]}, Amount: ${purchase[3]:.2f}")
        else:
            print("No purchase orders found.")
    
    # ===== INVOICING =====
    def invoicing_menu(self):
        while True:
            print("\n--- Invoicing ---")
            print("1. Generate Invoice for Sale")
            print("2. View Invoice Details")
            print("3. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.generate_invoice()
            elif choice == "2":
                self.view_invoice_details()
            elif choice == "3":
                break
            else:
                print("Invalid option!")
    
    def generate_invoice(self):
        print("\n--- Generate Invoice ---")
        try:
            sale_id = int(input("Sale ID: "))
            due_days = int(input("Due in how many days? (default 30): ") or 30)
            
            invoice_id = self.invoicing.generate_invoice(sale_id, due_days)
            if invoice_id:
                print("Invoice generated successfully!")
        except ValueError:
            print("Error: Please enter valid numbers!")
    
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
                print("Invoice not found!")
        except ValueError:
            print("Error: Please enter valid numbers!")
    
    # ===== RECEIPT MANAGEMENT =====
    def receipt_menu(self):
        while True:
            print("\n--- Receipt Management ---")
            print("1. Generate Receipt")
            print("2. View Receipt Details")
            print("3. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.generate_receipt()
            elif choice == "2":
                self.view_receipt_details()
            elif choice == "3":
                break
            else:
                print("Invalid option!")
    
    def generate_receipt(self):
        print("\n--- Generate Receipt ---")
        try:
            invoice_id = int(input("Invoice ID: "))
            amount_paid = float(input("Amount Paid: "))
            payment_method = input("Payment Method (Cash/Card/Transfer): ") or "Cash"
            
            receipt_id = self.receipts.generate_receipt(invoice_id, amount_paid, payment_method)
            if receipt_id:
                print("Receipt generated successfully!")
        except ValueError:
            print("Error: Please enter valid numbers!")
    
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
                print(f"Customer: {receipt[8]}")
            else:
                print("Receipt not found!")
        except ValueError:
            print("Error: Please enter valid numbers!")
    
    # ===== ESTIMATES/QUOTATIONS =====
    def estimates_menu(self):
        while True:
            print("\n--- Estimates/Quotations ---")
            print("1. Create Estimate")
            print("2. Convert Estimate to Sale")
            print("3. View Estimate Details")
            print("4. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.create_estimate()
            elif choice == "2":
                self.convert_estimate()
            elif choice == "3":
                self.view_estimate_details()
            elif choice == "4":
                break
            else:
                print("Invalid option!")
    
    def create_estimate(self):
        print("\n--- Create Estimate ---")
        try:
            customers = self.get_customers()
            if not customers:
                print("No customers found. Please add customers first in System Setup.")
                return
            
            print("\nAvailable Customers:")
            for customer in customers:
                print(f"ID: {customer[0]}, Name: {customer[1]}")
            
            customer_id = int(input("Select Customer ID: "))
            expiry_days = int(input("Estimate valid for how many days? (default 30): ") or 30)
            
            products = self.inventory.get_all_products()
            print("\nAvailable Products:")
            for product in products:
                print(f"ID: {product[0]}, Name: {product[1]}, Price: ${product[5]:.2f}")
            
            items = []
            while True:
                product_id = int(input("Product ID (0 to finish): "))
                if product_id == 0:
                    break
                quantity = int(input("Quantity: "))
                unit_price = float(input("Unit Price: "))
                
                items.append({
                    'product_id': product_id,
                    'quantity': quantity,
                    'unit_price': unit_price
                })
                print(f"Added: {quantity} units of product {product_id}")
            
            if items:
                estimate_id = self.estimates.create_estimate(customer_id, items, expiry_days)
                if estimate_id:
                    print("Estimate created successfully!")
        except ValueError:
            print("Error: Please enter valid numbers!")
    
    def convert_estimate(self):
        print("\n--- Convert Estimate to Sale ---")
        try:
            estimate_id = int(input("Estimate ID: "))
            sale_id = self.estimates.convert_estimate_to_sale(estimate_id)
            if sale_id:
                print(f"Estimate converted to sale! Sale ID: {sale_id}")
        except ValueError:
            print("Error: Please enter valid numbers!")
    
    def view_estimate_details(self):
        print("\n--- View Estimate Details ---")
        try:
            estimate_id = int(input("Estimate ID: "))
            estimate = self.estimates.get_estimate_details(estimate_id)
            
            if estimate:
                print(f"\nEstimate Details:")
                print(f"Estimate Number: {estimate[2]}")
                print(f"Date: {estimate[3]}")
                print(f"Expiry Date: {estimate[4]}")
                print(f"Total Amount: ${estimate[5]:.2f}")
                print(f"Status: {estimate[6]}")
                print(f"Customer: {estimate[7]}")
                
                # Show items
                items = self.estimates.get_estimate_items(estimate_id)
                if items:
                    print("\nItems:")
                    for item in items:
                        print(f"  - {item[6]}: {item[3]} x ${item[4]:.2f} = ${item[5]:.2f}")
            else:
                print("Estimate not found!")
        except ValueError:
            print("Error: Please enter valid numbers!")
    
    # ===== FINANCIAL REPORTS =====
    def reports_menu(self):
        while True:
            print("\n--- Financial Reports ---")
            print("1. Profit & Loss Statement")
            print("2. Balance Sheet")
            print("3. Cash Flow Statement")
            print("4. Sales Report")
            print("5. Back to Main Menu")
            
            choice = input("Select option: ")
            
            if choice == "1":
                self.profit_loss_report()
            elif choice == "2":
                self.balance_sheet_report()
            elif choice == "3":
                self.cash_flow_report()
            elif choice == "4":
                self.sales_report()
            elif choice == "5":
                break
            else:
                print("Invalid option!")
    
    def profit_loss_report(self):
        print("\n--- Profit & Loss Statement ---")
        try:
            start_date = input("Start Date (YYYY-MM-DD): ")
            end_date = input("End Date (YYYY-MM-DD): ")
            
            report = self.reports.profit_loss_statement(start_date, end_date)
            
            print(f"\nProfit & Loss Statement ({report['period']})")
            print("="*40)
            print(f"Revenue: ${report['revenue']:.2f}")
            print(f"Cost of Goods Sold: ${report['cogs']:.2f}")
            print(f"Gross Profit: ${report['gross_profit']:.2f}")
            print(f"Gross Margin: {report['gross_margin']:.1f}%")
            print(f"Expenses: ${report['expenses']:.2f}")
            print(f"Net Profit: ${report['net_profit']:.2f}")
            print(f"Net Margin: {report['net_margin']:.1f}%")
        except Exception as e:
            print(f"Error generating report: {e}")
    
    def balance_sheet_report(self):
        print("\n--- Balance Sheet ---")
        try:
            as_of_date = input("As of Date (YYYY-MM-DD): ")
            
            report = self.reports.balance_sheet(as_of_date)
            
            print(f"\nBalance Sheet (As of {report['as_of_date']})")
            print("="*50)
            print("ASSETS:")
            print(f"  Inventory: ${report['assets']['inventory']:.2f}")
            print(f"  Accounts Receivable: ${report['assets']['accounts_receivable']:.2f}")
            print(f"  Cash: ${report['assets']['cash']:.2f}")
            print(f"  TOTAL ASSETS: ${report['assets']['total_assets']:.2f}")
            print("\nLIABILITIES:")
            print(f"  Total Liabilities: ${report['liabilities']['total_liabilities']:.2f}")
            print("\nEQUITY:")
            print(f"  Retained Earnings: ${report['equity']['retained_earnings']:.2f}")
            print(f"  TOTAL EQUITY: ${report['equity']['total_equity']:.2f}")
        except Exception as e:
            print(f"Error generating report: {e}")
    
    def cash_flow_report(self):
        print("\n--- Cash Flow Statement ---")
        try:
            start_date = input("Start Date (YYYY-MM-DD): ")
            end_date = input("End Date (YYYY-MM-DD): ")
            
            report = self.reports.cash_flow_statement(start_date, end_date)
            
            print(f"\nCash Flow Statement ({report['period']})")
            print("="*40)
            print("OPERATING ACTIVITIES:")
            print(f"  Cash from Sales: ${report['operating_activities']['cash_from_sales']:.2f}")
            print(f"  Cash for Purchases: ${report['operating_activities']['cash_for_purchases']:.2f}")
            print(f"  Net Cash from Operations: ${report['operating_activities']['net_cash_operating']:.2f}")
            print(f"\nNET CASH FLOW: ${report['net_cash_flow']:.2f}")
        except Exception as e:
            print(f"Error generating report: {e}")
    
    def sales_report(self):
        print("\n--- Sales Report ---")
        try:
            start_date = input("Start Date (YYYY-MM-DD): ")
            end_date = input("End Date (YYYY-MM-DD): ")
            
            report = self.reports.sales_report(start_date, end_date)
            
            print(f"\nSales Report ({report['period']})")
            print("="*50)
            print("\nSALES TRANSACTIONS:")
            if report['sales_data']:
                for sale in report['sales_data']:
                    print(f"  Sale {sale[0]}: {sale[1]} - {sale[2]} - ${sale[3]:.2f} - {sale[5]}")
            else:
                print("  No sales in this period")
            
            print("\nTOP SELLING PRODUCTS:")
            if report['top_products']:
                for product in report['top_products']:
                    print(f"  {product[0]}: {product[1]} sold - ${product[2]:.2f} revenue")
            else:
                print("  No product sales in this period")
        except Exception as e:
            print(f"Error generating report: {e}")
    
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
    
    # ===== HELPER METHODS =====
    def get_db_connection(self):
        import sqlite3
        return sqlite3.connect("database/accounting.db")
    
    def run(self):
        print("Welcome to Accounting Software!")
        print("Initializing database...")
        
        # Initialize database
        self.db.init_database()
        print("Database initialized successfully!")
        
        while True:
            self.display_menu()
            choice = input("Select option: ")
            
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
                print("\nThank you for using Accounting Software! Goodbye!")
                break
            else:
                print("Invalid option! Please try again.")

if __name__ == "__main__":
    app = AccountingSoftware()
    app.run()