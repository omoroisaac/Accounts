# modules/reports.py
import sqlite3
from datetime import datetime, timedelta

class FinancialReports:
    def __init__(self, db_path):
        self.db_path = db_path
    
    def profit_loss_statement(self, start_date, end_date):
        """Generate Profit & Loss statement for a period"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Calculate Revenue
        cursor.execute('''
            SELECT COALESCE(SUM(total_amount), 0) 
            FROM sales 
            WHERE sale_date BETWEEN ? AND ?
        ''', (start_date, end_date))
        revenue = cursor.fetchone()[0]
        
        # Calculate Cost of Goods Sold (COGS)
        cursor.execute('''
            SELECT COALESCE(SUM(si.quantity * p.cost_price), 0)
            FROM sale_items si
            JOIN products p ON si.product_id = p.product_id
            JOIN sales s ON si.sale_id = s.sale_id
            WHERE s.sale_date BETWEEN ? AND ?
        ''', (start_date, end_date))
        cogs = cursor.fetchone()[0]
        
        # Calculate Gross Profit
        gross_profit = revenue - cogs
        
        # Calculate Expenses (simplified - in real system you'd have expenses table)
        cursor.execute('''
            SELECT COALESCE(SUM(total_amount), 0)
            FROM purchases
            WHERE purchase_date BETWEEN ? AND ?
        ''', (start_date, end_date))
        expenses = cursor.fetchone()[0]
        
        # Calculate Net Profit
        net_profit = gross_profit - expenses
        
        report = {
            'period': f"{start_date} to {end_date}",
            'revenue': revenue,
            'cogs': cogs,
            'gross_profit': gross_profit,
            'expenses': expenses,
            'net_profit': net_profit,
            'gross_margin': (gross_profit / revenue * 100) if revenue > 0 else 0,
            'net_margin': (net_profit / revenue * 100) if revenue > 0 else 0
        }
        
        conn.close()
        return report
    
    def balance_sheet(self, as_of_date):
        """Generate Balance Sheet as of specific date"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Assets
        # Inventory value
        cursor.execute('''
            SELECT COALESCE(SUM(quantity * cost_price), 0) 
            FROM products
        ''')
        inventory_value = cursor.fetchone()[0]
        
        # Accounts Receivable
        cursor.execute('''
            SELECT COALESCE(SUM(total_amount), 0)
            FROM invoices
            WHERE status IN ('unpaid', 'partially_paid') AND invoice_date <= ?
        ''', (as_of_date,))
        accounts_receivable = cursor.fetchone()[0]
        
        # Cash (simplified - total receipts)
        cursor.execute('''
            SELECT COALESCE(SUM(amount_paid), 0)
            FROM receipts
            WHERE receipt_date <= ?
        ''', (as_of_date,))
        cash = cursor.fetchone()[0]
        
        total_assets = inventory_value + accounts_receivable + cash
        
        # Equity
        # Retained Earnings (simplified)
        cursor.execute('''
            SELECT COALESCE(SUM(s.total_amount), 0) - COALESCE(SUM(p.total_amount), 0)
            FROM sales s, purchases p
            WHERE s.sale_date <= ? AND p.purchase_date <= ?
        ''', (as_of_date, as_of_date))
        retained_earnings = cursor.fetchone()[0] or 0
        
        # Basic accounting equation: Assets = Liabilities + Equity
        # For simplicity, we'll assume no liabilities in this basic version
        total_equity = retained_earnings
        total_liabilities = 0  # Would come from loans, accounts payable etc.
        
        balance_sheet = {
            'as_of_date': as_of_date,
            'assets': {
                'inventory': inventory_value,
                'accounts_receivable': accounts_receivable,
                'cash': cash,
                'total_assets': total_assets
            },
            'liabilities': {
                'total_liabilities': total_liabilities
            },
            'equity': {
                'retained_earnings': retained_earnings,
                'total_equity': total_equity
            }
        }
        
        conn.close()
        return balance_sheet
    
    def cash_flow_statement(self, start_date, end_date):
        """Generate Cash Flow statement for a period"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Cash from operating activities
        cursor.execute('''
            SELECT COALESCE(SUM(amount_paid), 0)
            FROM receipts r
            JOIN invoices i ON r.invoice_id = i.invoice_id
            WHERE r.receipt_date BETWEEN ? AND ?
        ''', (start_date, end_date))
        cash_from_sales = cursor.fetchone()[0]
        
        # Cash used in operating activities (purchases)
        cursor.execute('''
            SELECT COALESCE(SUM(total_amount), 0)
            FROM purchases
            WHERE purchase_date BETWEEN ? AND ?
        ''', (start_date, end_date))
        cash_for_purchases = cursor.fetchone()[0]
        
        net_cash_operating = cash_from_sales - cash_for_purchases
        
        # Net increase in cash
        net_cash_flow = net_cash_operating
        
        cash_flow = {
            'period': f"{start_date} to {end_date}",
            'operating_activities': {
                'cash_from_sales': cash_from_sales,
                'cash_for_purchases': cash_for_purchases,
                'net_cash_operating': net_cash_operating
            },
            'net_cash_flow': net_cash_flow
        }
        
        conn.close()
        return cash_flow
    
    def sales_report(self, start_date, end_date):
        """Generate detailed sales report"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.sale_id, s.sale_date, c.name as customer_name, 
                   s.total_amount, i.invoice_number, i.status as invoice_status
            FROM sales s
            LEFT JOIN customers c ON s.customer_id = c.customer_id
            LEFT JOIN invoices i ON s.sale_id = i.sale_id
            WHERE s.sale_date BETWEEN ? AND ?
            ORDER BY s.sale_date DESC
        ''', (start_date, end_date))
        
        sales_data = cursor.fetchall()
        
        # Top selling products
        cursor.execute('''
            SELECT p.name, SUM(si.quantity) as total_sold, 
                   SUM(si.quantity * si.unit_price) as total_revenue
            FROM sale_items si
            JOIN products p ON si.product_id = p.product_id
            JOIN sales s ON si.sale_id = s.sale_id
            WHERE s.sale_date BETWEEN ? AND ?
            GROUP BY p.product_id
            ORDER BY total_sold DESC
            LIMIT 10
        ''', (start_date, end_date))
        
        top_products = cursor.fetchall()
        
        report = {
            'period': f"{start_date} to {end_date}",
            'sales_data': sales_data,
            'top_products': top_products
        }
        
        conn.close()
        return report