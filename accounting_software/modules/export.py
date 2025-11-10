# modules/export.py
import csv
import json
from datetime import datetime

class ExportSystem:
    def __init__(self, db_path):
        self.db_path = db_path
    
    def export_to_csv(self, table_name, filename=None):
        """Export table data to CSV"""
        import sqlite3
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"export_{table_name}_{timestamp}.csv"
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(f"SELECT * FROM {table_name}")
        data = cursor.fetchall()
        
        # Get column names
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [column[1] for column in cursor.fetchall()]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(columns)
            writer.writerows(data)
        
        conn.close()
        print(f"✅ Data exported to {filename}")
        return filename
    
    def export_sales_report(self, start_date, end_date, filename=None):
        """Export sales report to CSV"""
        from modules.reports import FinancialReports
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"sales_report_{timestamp}.csv"
        
        reports = FinancialReports(self.db_path)
        sales_data = reports.sales_report(start_date, end_date)
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write header
            writer.writerow(['Sales Report', f'Period: {start_date} to {end_date}'])
            writer.writerow([])
            writer.writerow(['Sale ID', 'Date', 'Customer', 'Amount', 'Invoice', 'Status'])
            
            # Write sales data
            for sale in sales_data['sales_data']:
                writer.writerow(sale[:6])  # First 6 columns
            
            writer.writerow([])
            writer.writerow(['Top Products', 'Quantity Sold', 'Revenue'])
            
            # Write top products
            for product in sales_data['top_products']:
                writer.writerow(product)
        
        print(f"✅ Sales report exported to {filename}")
        return filename
    
    def export_financial_statements(self, period, filename=None):
        """Export financial statements to JSON"""
        from modules.reports import FinancialReports
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"financial_statements_{timestamp}.json"
        
        reports = FinancialReports(self.db_path)
        
        if '-' in period:
            start_date, end_date = period.split('-')
            pl = reports.profit_loss_statement(start_date.strip(), end_date.strip())
            cash_flow = reports.cash_flow_statement(start_date.strip(), end_date.strip())
            balance_sheet = reports.balance_sheet(end_date.strip())
        else:
            pl = reports.profit_loss_statement(f"{period}-01-01", f"{period}-12-31")
            cash_flow = reports.cash_flow_statement(f"{period}-01-01", f"{period}-12-31")
            balance_sheet = reports.balance_sheet(f"{period}-12-31")
        
        financial_data = {
            'period': period,
            'profit_loss': pl,
            'balance_sheet': balance_sheet,
            'cash_flow': cash_flow,
            'export_date': datetime.now().isoformat()
        }
        
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(financial_data, jsonfile, indent=2)
        
        print(f"✅ Financial statements exported to {filename}")
        return filename