# modules/export.py
import csv
import json
import os
from datetime import datetime
import sqlite3

class ExportSystem:
    def __init__(self, db_path):
        self.db_path = db_path
        self.export_dir = "exports"
        self.ensure_export_dir()
    
    def ensure_export_dir(self):
        """Create export directory if it doesn't exist"""
        if not os.path.exists(self.export_dir):
            os.makedirs(self.export_dir)
    
    def export_to_csv(self, table_name, filename=None):
        """Export table data to CSV"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.export_dir}/{table_name}_export_{timestamp}.csv"
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute(f"SELECT * FROM {table_name}")
            data = cursor.fetchall()
            
            # Get column names
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = [column[1] for column in cursor.fetchall()]
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(columns)
                writer.writerows(data)
            
            print(f"✅ Data exported to {filename}")
            return filename
        except Exception as e:
            print(f"❌ Export failed: {e}")
            return None
        finally:
            conn.close()
    
    def export_financial_report(self, report_type, start_date, end_date, filename=None):
        """Export financial reports to CSV"""
        from modules.reports import FinancialReports
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.export_dir}/{report_type}_{timestamp}.csv"
        
        reports = FinancialReports(self.db_path)
        
        if report_type == "profit_loss":
            data = reports.profit_loss_statement(start_date, end_date)
        elif report_type == "sales":
            data = reports.sales_report(start_date, end_date)
        else:
            print("❌ Unknown report type")
            return None
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            if report_type == "profit_loss":
                writer.writerow(['Profit & Loss Statement', f'Period: {start_date} to {end_date}'])
                writer.writerow([])
                writer.writerow(['Category', 'Amount', 'Description'])
                writer.writerow(['Revenue', f"${data['revenue']['total']:,.2f}", data['revenue']['description']])
                writer.writerow(['COGS', f"${data['cogs']['total']:,.2f}", data['cogs']['description']])
                writer.writerow(['Gross Profit', f"${data['gross_profit']['total']:,.2f}", data['gross_profit']['description']])
                writer.writerow(['Operating Expenses', f"${data['operating_expenses']['total']:,.2f}", data['operating_expenses']['description']])
                writer.writerow(['Net Income', f"${data['net_income']['total']:,.2f}", data['net_income']['description']])
            
            elif report_type == "sales":
                writer.writerow(['Sales Analysis Report', f'Period: {start_date} to {end_date}'])
                writer.writerow([])
                writer.writerow(['Total Sales', data['summary']['total_sales']])
                writer.writerow(['Total Revenue', f"${data['summary']['total_revenue']:,.2f}"])
                writer.writerow(['Average Sale', f"${data['summary']['average_sale']:,.2f}"])
                writer.writerow([])
                writer.writerow(['Top Customers', 'Sales Count', 'Total Spent'])
                for customer in data['sales_by_customer'][:10]:
                    writer.writerow([customer[0], customer[1], f"${customer[2]:,.2f}"])
        
        print(f"✅ {report_type} report exported to {filename}")
        return filename
    
    def export_invoice_to_text(self, invoice_id, filename=None):
        """Export invoice to formatted text file"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT i.*, c.name, c.address, c.email, c.phone, c.tax_id
                FROM invoices i
                JOIN sales s ON i.sale_id = s.sale_id
                JOIN customers c ON s.customer_id = c.customer_id
                WHERE i.invoice_id = ?
            ''', (invoice_id,))
            invoice = cursor.fetchone()
            
            if not invoice:
                print("❌ Invoice not found!")
                return None
            
            if not filename:
                filename = f"{self.export_dir}/invoice_{invoice[2]}_{datetime.now().strftime('%Y%m%d')}.txt"
            
            with open(filename, 'w', encoding='utf-8') as file:
                file.write("=" * 50 + "\n")
                file.write(f"INVOICE: {invoice[2]}\n")
                file.write("=" * 50 + "\n")
                file.write(f"Date: {invoice[3]}\n")
                file.write(f"Due Date: {invoice[4]}\n")
                file.write(f"Status: {invoice[7]}\n")
                file.write("\n")
                file.write("BILL TO:\n")
                file.write(f"{invoice[8]}\n")
                file.write(f"{invoice[9]}\n")
                file.write(f"Phone: {invoice[10]}\n")
                if invoice[11]:
                    file.write(f"Tax ID: {invoice[11]}\n")
                file.write("\n")
                file.write("=" * 50 + "\n")
                file.write(f"TOTAL AMOUNT: ${invoice[5]:,.2f}\n")
                file.write("=" * 50 + "\n")
            
            print(f"✅ Invoice exported to {filename}")
            return filename
            
        except Exception as e:
            print(f"❌ Export failed: {e}")
            return None
        finally:
            conn.close()
    
    def export_products_catalog(self, filename=None):
        """Export product catalog with pricing"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.export_dir}/product_catalog_{timestamp}.csv"
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT name, description, sku, cost_price, selling_price, quantity, category
            FROM products
            ORDER BY category, name
        ''')
        
        products = cursor.fetchall()
        conn.close()
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['Product Catalog - Generated ' + datetime.now().strftime('%Y-%m-%d')])
            writer.writerow([])
            writer.writerow(['Name', 'Description', 'SKU', 'Cost Price', 'Selling Price', 'Stock', 'Category', 'Margin %'])
            
            for product in products:
                name, description, sku, cost_price, selling_price, quantity, category = product
                margin = ((selling_price - cost_price) / cost_price * 100) if cost_price > 0 else 0
                writer.writerow([name, description, sku, f"${cost_price:.2f}", f"${selling_price:.2f}", quantity, category, f"{margin:.1f}%"])
        
        print(f"✅ Product catalog exported to {filename}")
        return filename