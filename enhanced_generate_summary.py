    def _generate_summary_report(self, cur, start_date, end_date, period_label):
        """Generate a comprehensive summary report with detailed analytics."""
        query_filter = ""
        params = []
        
        if start_date and end_date:
            query_filter = " WHERE date(date) BETWEEN ? AND ?"
            params = [start_date.isoformat(), end_date.isoformat()]
        
        # Sales
        cur.execute(f"SELECT IFNULL(SUM(total),0) as s FROM sales{query_filter}", params)
        sales_total = cur.fetchone()["s"] or 0.0
        cur.execute(f"SELECT COUNT(*) as c FROM sales{query_filter}", params)
        sales_count = cur.fetchone()["c"] or 0
        
        # Purchases
        cur.execute(f"SELECT IFNULL(SUM(total),0) as p FROM purchases{query_filter}", params)
        purchases_total = cur.fetchone()["p"] or 0.0
        cur.execute(f"SELECT COUNT(*) as c FROM purchases{query_filter}", params)
        purchases_count = cur.fetchone()["c"] or 0
        
        # Expenses
        cur.execute(f"SELECT IFNULL(SUM(amount),0) as e FROM expenses{query_filter}", params)
        expenses_total = cur.fetchone()["e"] or 0.0
        cur.execute(f"SELECT COUNT(*) as c FROM expenses{query_filter}", params)
        expenses_count = cur.fetchone()["c"] or 0
        
        # Payments
        cur.execute(f"SELECT IFNULL(SUM(amount),0) as cp FROM customer_payments{query_filter}", params)
        cust_payments = cur.fetchone()["cp"] or 0.0
        cur.execute(f"SELECT IFNULL(SUM(amount),0) as sp FROM supplier_payments{query_filter}", params)
        sup_payments = cur.fetchone()["sp"] or 0.0
        
        # Calculate financial metrics
        total_revenue = sales_total
        total_costs = purchases_total + expenses_total
        gross_profit = sales_total - purchases_total
        net_profit = gross_profit - expenses_total
        profit_margin = (gross_profit / sales_total * 100) if sales_total > 0 else 0
        avg_sale = sales_total / sales_count if sales_count > 0 else 0
        
        # Outstanding balances
        cur.execute("SELECT IFNULL(SUM(opening_balance),0) as ob FROM customers")
        cust_opening = cur.fetchone()["ob"] or 0
        receivables = cust_opening + sales_total - cust_payments
        
        cur.execute("SELECT IFNULL(SUM(opening_balance),0) as ob FROM suppliers")
        sup_opening = cur.fetchone()["ob"] or 0
        payables = sup_opening + purchases_total - sup_payments
        
        cash_flow = cust_payments - sup_payments - expenses_total
        
        # Top 5 Customers by sales
        cur.execute(f"""
            SELECT c.name, IFNULL(SUM(s.total),0) as total
            FROM customers c
            LEFT JOIN sales s ON c.id = s.customer_id{query_filter.replace('date', 's.date') if query_filter else ''}
            GROUP BY c.id, c.name
            ORDER BY total DESC
            LIMIT 5
        """, params if query_filter else [])
        top_customers = cur.fetchall()
        
        # Top 5 Products by quantity sold
        cur.execute(f"""
            SELECT p.name, IFNULL(SUM(si.qty),0) as qty, IFNULL(SUM(si.amount),0) as revenue
            FROM products p
            LEFT JOIN sales_items si ON p.id = si.product_id
            LEFT JOIN sales s ON si.sale_id = s.id{query_filter.replace('date', 's.date') if query_filter else ''}
            GROUP BY p.id, p.name
            ORDER BY qty DESC
            LIMIT 5
        """, params if query_filter else [])
        top_products = cur.fetchall()
        
        # Inventory status
        cur.execute("SELECT COUNT(*) as low_stock FROM products WHERE IFNULL(stock, 0) < 100")
        low_stock_count = cur.fetchone()["low_stock"] or 0
        
        cur.execute("SELECT IFNULL(SUM(stock * price), 0) as inv_value FROM products")
        inventory_value = cur.fetchone()["inv_value"] or 0
        
        return {
            'sales': sales_total,
            'sales_count': sales_count,
            'purchases': purchases_total,
            'purchases_count': purchases_count,
            'other_exp': expenses_total,
            'expenses_count': expenses_count,
            'cust_pay': cust_payments,
            'sup_pay': sup_payments,
            'net': net_profit,
            'gross_profit': gross_profit,
            'profit_margin': profit_margin,
            'total_revenue': total_revenue,
            'total_costs': total_costs,
            'avg_sale': avg_sale,
            'receivables': receivables,
            'payables': payables,
            'cash_flow': cash_flow,
            'top_customers': top_customers,
            'top_products': top_products,
            'low_stock_count': low_stock_count,
            'inventory_value': inventory_value,
        }
