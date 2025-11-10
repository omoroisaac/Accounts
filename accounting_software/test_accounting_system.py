# test_accounting_system.py
import sqlite3
import os
from modules.database import Database
from modules.inventory import Inventory
from modules.sales import Sales
from modules.invoicing import Invoicing
from modules.purchases import Purchases
from modules.receipts import Receipts
from modules.estimates import Estimates
from modules.reports import FinancialReports

class AccountingSystemTester:
    def __init__(self):
        self.test_db_path = "database/test_accounting.db"
        self.setup_test_environment()
    
    def setup_test_environment(self):
        """Set up a test database"""
        # Initialize test database
        self.db = Database()
        
        # Initialize modules with test database
        self.inventory = Inventory("database/accounting.db")
        self.sales = Sales("database/accounting.db")
        self.invoicing = Invoicing("database/accounting.db")
        self.purchases = Purchases("database/accounting.db")
        self.receipts = Receipts("database/accounting.db")
        self.estimates = Estimates("database/accounting.db")
        self.reports = FinancialReports("database/accounting.db")
    
    def run_all_tests(self):
        """Run all test cases"""
        print("🧪 RUNNING ACCOUNTING SYSTEM TESTS")
        print("=" * 50)
        
        tests = [
            self.test_database_creation,
            self.test_inventory_operations,
            self.test_customer_management,
            self.test_supplier_management,
            self.test_sales_workflow,
            self.test_purchase_workflow,
            self.test_invoicing_workflow,
            self.test_estimates_workflow,
            self.test_financial_reports
        ]
        
        passed = 0
        failed = 0
        
        for test in tests:
            try:
                test()
                print(f"✅ {test.__name__}: PASSED")
                passed += 1
            except Exception as e:
                print(f"❌ {test.__name__}: FAILED - {e}")
                failed += 1
        
        print("=" * 50)
        print(f"RESULTS: {passed} passed, {failed} failed")
        
        if failed == 0:
            print("🎉 ALL TESTS PASSED! System is ready for production.")
        else:
            print("⚠️  Some tests failed. Please review before deployment.")
    
    def test_database_creation(self):
        """Test if database and tables are created properly"""
        conn = sqlite3.connect("database/accounting.db")
        cursor = conn.cursor()
        
        # Check if all tables exist
        tables = ['products', 'customers', 'suppliers', 'sales', 'purchases', 
                 'invoices', 'receipts', 'estimates']
        
        for table in tables:
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,))
            result = cursor.fetchone()
            if not result:
                raise Exception(f"Table '{table}' not found")
        
        conn.close()
    
    def test_inventory_operations(self):
        """Test inventory management functions"""
        # Test adding product
        product_id = self.inventory.add_product(
            "Test Product", "Test Description", "TEST001", 
            10.0, 15.0, 100, 10, "Test Category"
        )
        
        if not product_id:
            raise Exception("Failed to add product")
        
        # Test stock update
        self.inventory.update_stock(product_id, 50, "set")
        
        # Test retrieving products
        products = self.inventory.get_all_products()
        if len(products) == 0:
            raise Exception("No products found")
    
    def test_customer_management(self):
        """Test customer management"""
        conn = sqlite3.connect("database/accounting.db")
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO customers (name, email, phone, address)
            VALUES (?, ?, ?, ?)
        ''', ("Test Customer", "test@example.com", "123456789", "Test Address"))
        
        customer_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        if not customer_id:
            raise Exception("Failed to add customer")
    
    def test_supplier_management(self):
        """Test supplier management"""
        supplier_id = self.purchases.add_supplier(
            "Test Supplier", "Test Contact", "supplier@test.com", 
            "987654321", "Test Supplier Address"
        )
        
        if not supplier_id:
            raise Exception("Failed to add supplier")
    
    def test_sales_workflow(self):
        """Test complete sales workflow"""
        # Get or create test customer
        conn = sqlite3.connect("database/accounting.db")
        cursor = conn.cursor()
        cursor.execute("SELECT customer_id FROM customers LIMIT 1")
        customer = cursor.fetchone()
        
        if not customer:
            cursor.execute('''
                INSERT INTO customers (name, email) VALUES (?, ?)
            ''', ("Sales Test Customer", "sales@test.com"))
            customer_id = cursor.lastrowid
            conn.commit()
        else:
            customer_id = customer[0]
        
        # Get a product
        cursor.execute("SELECT product_id FROM products LIMIT 1")
        product = cursor.fetchone()
        if not product:
            raise Exception("No products available for sales test")
        product_id = product[0]
        
        conn.close()
        
        # Create sale
        items = [{'product_id': product_id, 'quantity': 2, 'unit_price': 15.0}]
        sale_id = self.sales.create_sale(customer_id, items)
        
        if not sale_id:
            raise Exception("Failed to create sale")
        
        # Test invoicing
        invoice_id = self.invoicing.generate_invoice(sale_id)
        if not invoice_id:
            raise Exception("Failed to generate invoice")
    
    def test_purchase_workflow(self):
        """Test complete purchase workflow"""
        # Get or create supplier
        conn = sqlite3.connect("database/accounting.db")
        cursor = conn.cursor()
        cursor.execute("SELECT supplier_id FROM suppliers LIMIT 1")
        supplier = cursor.fetchone()
        
        if not supplier:
            cursor.execute('''
                INSERT INTO suppliers (name, contact_person) VALUES (?, ?)
            ''', ("Purchase Test Supplier", "Purchase Contact"))
            supplier_id = cursor.lastrowid
            conn.commit()
        else:
            supplier_id = supplier[0]
        
        # Get a product
        cursor.execute("SELECT product_id FROM products LIMIT 1")
        product = cursor.fetchone()
        if not product:
            raise Exception("No products available for purchase test")
        product_id = product[0]
        
        conn.close()
        
        # Create purchase
        items = [{'product_id': product_id, 'quantity': 10, 'unit_price': 8.0}]
        purchase_id = self.purchases.create_purchase(supplier_id, items)
        
        if not purchase_id:
            raise Exception("Failed to create purchase")
    
    def test_invoicing_workflow(self):
        """Test invoicing and receipt workflow"""
        conn = sqlite3.connect("database/accounting.db")
        cursor = conn.cursor()
        
        # Get an invoice
        cursor.execute("SELECT invoice_id FROM invoices LIMIT 1")
        invoice = cursor.fetchone()
        conn.close()
        
        if invoice:
            invoice_id = invoice[0]
            # Test receipt generation
            receipt_id = self.receipts.generate_receipt(invoice_id, 25.0, "Cash")
            if not receipt_id:
                raise Exception("Failed to generate receipt")
    
    def test_estimates_workflow(self):
        """Test estimates workflow"""
        # Get or create customer
        conn = sqlite3.connect("database/accounting.db")
        cursor = conn.cursor()
        cursor.execute("SELECT customer_id FROM customers LIMIT 1")
        customer = cursor.fetchone()
        
        if not customer:
            cursor.execute('''
                INSERT INTO customers (name, email) VALUES (?, ?)
            ''', ("Estimate Test Customer", "estimate@test.com"))
            customer_id = cursor.lastrowid
            conn.commit()
        else:
            customer_id = customer[0]
        
        # Get a product
        cursor.execute("SELECT product_id FROM products LIMIT 1")
        product = cursor.fetchone()
        if not product:
            raise Exception("No products available for estimate test")
        product_id = product[0]
        
        conn.close()
        
        # Create estimate
        items = [{'product_id': product_id, 'quantity': 5, 'unit_price': 12.0}]
        estimate_id = self.estimates.create_estimate(customer_id, items)
        
        if not estimate_id:
            raise Exception("Failed to create estimate")
    
    def test_financial_reports(self):
        """Test financial report generation"""
        # Test Profit & Loss
        pl_report = self.reports.profit_loss_statement("2024-01-01", "2024-12-31")
        if not isinstance(pl_report, dict):
            raise Exception("Profit & Loss report failed")
        
        # Test Balance Sheet
        balance_sheet = self.reports.balance_sheet("2024-12-31")
        if not isinstance(balance_sheet, dict):
            raise Exception("Balance Sheet report failed")
        
        # Test Cash Flow
        cash_flow = self.reports.cash_flow_statement("2024-01-01", "2024-12-31")
        if not isinstance(cash_flow, dict):
            raise Exception("Cash Flow report failed")

if __name__ == "__main__":
    tester = AccountingSystemTester()
    tester.run_all_tests()