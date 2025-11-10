# modules/reports.py
import sqlite3
from datetime import datetime, timedelta

class FinancialReports:
    def __init__(self, db_path):
        self.db_path = db_path
    
    def profit_loss_statement(self, start_date, end_date):
        """Generate comprehensive Profit & Loss statement"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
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
            
            # Calculate Operating Expenses (purchases as proxy for expenses)
            cursor.execute('''
                SELECT COALESCE(SUM(total_amount), 0)
                FROM purchases
                WHERE purchase_date BETWEEN ? AND ?
            ''', (start_date, end_date))
            operating_expenses = cursor.fetchone()[0]
            
            # Calculate Operating Income
            operating_income = gross_profit - operating_expenses
            
            # Calculate Net Income (simplified - no taxes/interest in this version)
            net_income = operating_income
            
            report = {
                'period': f"{start_date} to {end_date}",
                'revenue': {
                    'total': revenue,
                    'description': 'Total Sales Revenue'
                },
                'cogs': {
                    'total': cogs,
                    'description': 'Cost of Goods Sold'
                },
                'gross_profit': {
                    'total': gross_profit,
                    'margin_percentage': (gross_profit / revenue * 100) if revenue > 0 else 0,
                    'description': 'Gross Profit'
                },
                'operating_expenses': {
                    'total': operating_expenses,
                    'description': 'Operating Expenses'
                },
                'operating_income': {
                    'total': operating_income,
                    'margin_percentage': (operating_income / revenue * 100) if revenue > 0 else 0,
                    'description': 'Operating Income'
                },
                'net_income': {
                    'total': net_income,
                    'margin_percentage': (net_income / revenue * 100) if revenue > 0 else 0,
                    'description': 'Net Income'
                }
            }
            
            return report
            
        except Exception as e:
            print(f"Error generating P&L statement: {e}")
            return None
        finally:
            conn.close()
    
    def balance_sheet(self, as_of_date):
        """Generate detailed Balance Sheet"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # ASSETS
            # Current Assets
            # Cash (from receipts)
            cursor.execute('''
                SELECT COALESCE(SUM(amount_paid), 0)
                FROM receipts
                WHERE receipt_date <= ?
            ''', (as_of_date,))
            cash = cursor.fetchone()[0]
            
            # Accounts Receivable (unpaid invoices)
            cursor.execute('''
                SELECT COALESCE(SUM(i.total_amount - COALESCE(SUM(r.amount_paid), 0)), 0)
                FROM invoices i
                LEFT JOIN receipts r ON i.invoice_id = r.invoice_id
                WHERE i.invoice_date <= ? AND i.status IN ('unpaid', 'partially_paid')
                GROUP BY i.invoice_id
            ''', (as_of_date,))
            accounts_receivable_result = cursor.fetchone()
            accounts_receivable = accounts_receivable_result[0] if accounts_receivable_result else 0
            
            # Inventory Value
            cursor.execute('''
                SELECT COALESCE(SUM(quantity * cost_price), 0)
                FROM products
            ''')
            inventory = cursor.fetchone()[0]
            
            total_current_assets = cash + accounts_receivable + inventory
            
            # Fixed Assets (simplified - would normally have depreciation)
            fixed_assets = 0  # In a real system, this would come from fixed assets table
            
            total_assets = total_current_assets + fixed_assets
            
            # LIABILITIES
            # Accounts Payable (simplified - unpaid purchases)
            cursor.execute('''
                SELECT COALESCE(SUM(total_amount), 0)
                FROM purchases
                WHERE purchase_date <= ?
            ''', (as_of_date,))
            accounts_payable = cursor.fetchone()[0]  # Simplified
            
            total_liabilities = accounts_payable
            
            # EQUITY
            # Retained Earnings (Net Income to date)
            cursor.execute('''
                SELECT COALESCE(SUM(s.total_amount), 0) - COALESCE(SUM(p.total_amount), 0)
                FROM sales s, purchases p
                WHERE s.sale_date <= ? AND p.purchase_date <= ?
            ''', (as_of_date, as_of_date))
            retained_earnings_result = cursor.fetchone()
            retained_earnings = retained_earnings_result[0] if retained_earnings_result else 0
            
            total_equity = retained_earnings
            
            # Basic accounting equation check
            accounting_equation_holds = abs(total_assets - (total_liabilities + total_equity)) < 0.01
            
            balance_sheet = {
                'as_of_date': as_of_date,
                'assets': {
                    'current_assets': {
                        'cash': cash,
                        'accounts_receivable': accounts_receivable,
                        'inventory': inventory,
                        'total_current_assets': total_current_assets
                    },
                    'fixed_assets': fixed_assets,
                    'total_assets': total_assets
                },
                'liabilities': {
                    'accounts_payable': accounts_payable,
                    'total_liabilities': total_liabilities
                },
                'equity': {
                    'retained_earnings': retained_earnings,
                    'total_equity': total_equity
                },
                'accounting_equation_holds': accounting_equation_holds
            }
            
            return balance_sheet
            
        except Exception as e:
            print(f"Error generating balance sheet: {e}")
            return None
        finally:
            conn.close()
    
    def cash_flow_statement(self, start_date, end_date):
        """Generate Cash Flow Statement"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Cash from Operating Activities
            cursor.execute('''
                SELECT COALESCE(SUM(amount_paid), 0)
                FROM receipts r
                JOIN invoices i ON r.invoice_id = i.invoice_id
                WHERE r.receipt_date BETWEEN ? AND ?
            ''', (start_date, end_date))
            cash_from_customers = cursor.fetchone()[0]
            
            cursor.execute('''
                SELECT COALESCE(SUM(total_amount), 0)
                FROM purchases
                WHERE purchase_date BETWEEN ? AND ?
            ''', (start_date, end_date))
            cash_to_suppliers = cursor.fetchone()[0]
            
            net_cash_operating = cash_from_customers - cash_to_suppliers
            
            # Cash from Investing Activities (simplified - no investments in this version)
            cash_investing = 0
            
            # Cash from Financing Activities (simplified - no financing in this version)
            cash_financing = 0
            
            # Net Change in Cash
            net_cash_flow = net_cash_operating + cash_investing + cash_financing
            
            # Beginning Cash Balance
            cursor.execute('''
                SELECT COALESCE(SUM(amount_paid), 0)
                FROM receipts
                WHERE receipt_date < ?
            ''', (start_date,))
            beginning_cash = cursor.fetchone()[0]
            
            # Ending Cash Balance
            ending_cash = beginning_cash + net_cash_flow
            
            cash_flow = {
                'period': f"{start_date} to {end_date}",
                'operating_activities': {
                    'cash_from_customers': cash_from_customers,
                    'cash_to_suppliers': cash_to_suppliers,
                    'net_cash_operating': net_cash_operating
                },
                'investing_activities': {
                    'net_cash_investing': cash_investing
                },
                'financing_activities': {
                    'net_cash_financing': cash_financing
                },
                'net_cash_flow': net_cash_flow,
                'beginning_cash': beginning_cash,
                'ending_cash': ending_cash
            }
            
            return cash_flow
            
        except Exception as e:
            print(f"Error generating cash flow statement: {e}")
            return None
        finally:
            conn.close()
    
    def sales_report(self, start_date, end_date):
        """Generate detailed sales analysis report"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Sales Summary
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_sales,
                    COALESCE(SUM(total_amount), 0) as total_revenue,
                    AVG(total_amount) as average_sale
                FROM sales 
                WHERE sale_date BETWEEN ? AND ?
            ''', (start_date, end_date))
            summary = cursor.fetchone()
            
            # Sales by Customer
            cursor.execute('''
                SELECT 
                    c.name as customer_name,
                    COUNT(s.sale_id) as sales_count,
                    SUM(s.total_amount) as total_spent
                FROM sales s
                JOIN customers c ON s.customer_id = c.customer_id
                WHERE s.sale_date BETWEEN ? AND ?
                GROUP BY c.customer_id
                ORDER BY total_spent DESC
            ''', (start_date, end_date))
            sales_by_customer = cursor.fetchall()
            
            # Top Selling Products
            cursor.execute('''
                SELECT 
                    p.name as product_name,
                    SUM(si.quantity) as total_quantity,
                    SUM(si.quantity * si.unit_price) as total_revenue,
                    SUM(si.quantity * p.cost_price) as total_cost,
                    SUM(si.quantity * (si.unit_price - p.cost_price)) as total_profit
                FROM sale_items si
                JOIN products p ON si.product_id = p.product_id
                JOIN sales s ON si.sale_id = s.sale_id
                WHERE s.sale_date BETWEEN ? AND ?
                GROUP BY p.product_id
                ORDER BY total_revenue DESC
                LIMIT 10
            ''', (start_date, end_date))
            top_products = cursor.fetchall()
            
            # Daily Sales Trend
            cursor.execute('''
                SELECT 
                    sale_date,
                    COUNT(*) as sales_count,
                    SUM(total_amount) as daily_revenue
                FROM sales
                WHERE sale_date BETWEEN ? AND ?
                GROUP BY sale_date
                ORDER BY sale_date
            ''', (start_date, end_date))
            daily_trend = cursor.fetchall()
            
            report = {
                'period': f"{start_date} to {end_date}",
                'summary': {
                    'total_sales': summary[0],
                    'total_revenue': summary[1],
                    'average_sale': summary[2] or 0
                },
                'sales_by_customer': sales_by_customer,
                'top_products': top_products,
                'daily_trend': daily_trend
            }
            
            return report
            
        except Exception as e:
            print(f"Error generating sales report: {e}")
            return None
        finally:
            conn.close()
    
    def inventory_valuation_report(self):
        """Generate inventory valuation report"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT 
                    product_id,
                    name,
                    sku,
                    quantity,
                    cost_price,
                    selling_price,
                    (quantity * cost_price) as total_cost_value,
                    (quantity * selling_price) as total_retail_value,
                    category
                FROM products
                ORDER BY total_cost_value DESC
            ''')
            
            inventory_data = cursor.fetchall()
            
            # Summary statistics
            total_items = len(inventory_data)
            total_cost_value = sum(item[6] for item in inventory_data)
            total_retail_value = sum(item[7] for item in inventory_data)
            
            # Low stock items
            cursor.execute('''
                SELECT COUNT(*) 
                FROM products 
                WHERE quantity <= min_stock_level
            ''')
            low_stock_count = cursor.fetchone()[0]
            
            report = {
                'inventory_items': inventory_data,
                'summary': {
                    'total_items': total_items,
                    'total_cost_value': total_cost_value,
                    'total_retail_value': total_retail_value,
                    'low_stock_count': low_stock_count
                }
            }
            
            return report
            
        except Exception as e:
            print(f"Error generating inventory report: {e}")
            return None
        finally:
            conn.close()
    
    def customer_aging_report(self):
        """Generate accounts receivable aging report"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT 
                    c.customer_id,
                    c.name,
                    c.email,
                    c.phone,
                    i.invoice_number,
                    i.invoice_date,
                    i.due_date,
                    i.total_amount,
                    (i.total_amount - COALESCE(SUM(r.amount_paid), 0)) as amount_due,
                    CASE 
                        WHEN DATE(i.due_date) < DATE('now') THEN 'Overdue'
                        WHEN DATE(i.due_date) <= DATE('now', '+30 days') THEN 'Due Soon'
                        ELSE 'Not Due'
                    END as aging_status
                FROM invoices i
                JOIN customers c ON i.sale_id IN (SELECT sale_id FROM sales WHERE customer_id = c.customer_id)
                LEFT JOIN receipts r ON i.invoice_id = r.invoice_id
                WHERE i.status IN ('unpaid', 'partially_paid')
                GROUP BY i.invoice_id
                HAVING amount_due > 0
                ORDER BY i.due_date
            ''')
            
            aging_data = cursor.fetchall()
            
            # Summary by aging category
            cursor.execute('''
                SELECT 
                    CASE 
                        WHEN DATE(i.due_date) < DATE('now') THEN 'Overdue'
                        WHEN DATE(i.due_date) <= DATE('now', '+30 days') THEN 'Due Soon'
                        ELSE 'Not Due'
                    END as aging_category,
                    COUNT(*) as invoice_count,
                    SUM(i.total_amount - COALESCE(SUM(r.amount_paid), 0)) as total_amount_due
                FROM invoices i
                LEFT JOIN receipts r ON i.invoice_id = r.invoice_id
                WHERE i.status IN ('unpaid', 'partially_paid')
                GROUP BY aging_category
                HAVING total_amount_due > 0
            ''')
            
            aging_summary = cursor.fetchall()
            
            report = {
                'aging_details': aging_data,
                'aging_summary': aging_summary,
                'report_date': datetime.now().date().isoformat()
            }
            
            return report
            
        except Exception as e:
            print(f"Error generating aging report: {e}")
            return None
        finally:
            conn.close()