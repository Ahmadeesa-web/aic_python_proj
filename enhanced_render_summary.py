    def _render_summary_report(self, data, title):
        """Render comprehensive summary view with professional KPI cards and analytics."""
        for w in self.report_display.winfo_children(): w.destroy()
        
        # Create scrollable frame
        canvas = tk.Canvas(self.report_display, bg=BG_COLOR, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.report_display, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style='TFrame')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Title
        ttk.Label(scrollable_frame, text=title, font=("Segoe UI", 18, "bold")).pack(pady=(0, 20), anchor='w')
        
        # Helper for cards
        def kpi_card(parent, label, value, color, icon, subtitle=""):
            card = ttk.Frame(parent, style='Card.TFrame', padding=15)
            ttk.Label(card, text=f"{icon} {label}", font=("Segoe UI", 9, "bold"), foreground='#64748B', background=PANEL_BG).pack(anchor='w')
            ttk.Label(card, text=value, font=("Segoe UI", 18, "bold"), foreground=color, background=PANEL_BG).pack(anchor='w', pady=(5, 0))
            if subtitle:
                ttk.Label(card, text=subtitle, font=("Segoe UI", 8), foreground='#94A3B8', background=PANEL_BG).pack(anchor='w', pady=(2, 0))
            return card
        
        # Section 1: Financial Overview
        ttk.Label(scrollable_frame, text="💰 Financial Overview", font=("Segoe UI", 14, "bold")).pack(pady=(10, 10), anchor='w')
        
        grid1 = ttk.Frame(scrollable_frame, style='Panel.TFrame')
        grid1.pack(fill='x', pady=5)
        
        r1 = ttk.Frame(grid1, style='Panel.TFrame')
        r1.pack(fill='x', pady=5)
        kpi_card(r1, "TOTAL REVENUE", f"Rs{data['total_revenue']:,.2f}", "#10B981", "💵", 
                f"{data['sales_count']} transactions").pack(side='left', fill='x', expand=True, padx=(0, 10))
        kpi_card(r1, "TOTAL COSTS", f"Rs{data['total_costs']:,.2f}", "#F59E0B", "💸",
                f"Purchases + Expenses").pack(side='left', fill='x', expand=True, padx=(0, 10))
        kpi_card(r1, "GROSS PROFIT", f"Rs{data['gross_profit']:,.2f}", "#06B6D4", "📊",
                f"{data['profit_margin']:.1f}% margin").pack(side='left', fill='x', expand=True)
        
        r2 = ttk.Frame(grid1, style='Panel.TFrame')
        r2.pack(fill='x', pady=5)
        net_color = "#10B981" if data['net'] >= 0 else "#EF4444"
        kpi_card(r2, "NET PROFIT", f"Rs{data['net']:,.2f}", net_color, "📈",
                "After all expenses").pack(side='left', fill='x', expand=True, padx=(0, 10))
        kpi_card(r2, "AVG SALE VALUE", f"Rs{data['avg_sale']:,.2f}", "#8B5CF6", "🎯",
                f"Per transaction").pack(side='left', fill='x', expand=True, padx=(0, 10))
        kpi_card(r2, "TRANSACTIONS", f"{data['sales_count'] + data['purchases_count']}", "#6366F1", "📝",
                f"{data['sales_count']} sales, {data['purchases_count']} purchases").pack(side='left', fill='x', expand=True)
        
        # Section 2: Cash Flow & Balances
        ttk.Label(scrollable_frame, text="💳 Cash Flow & Outstanding Balances", font=("Segoe UI", 14, "bold")).pack(pady=(20, 10), anchor='w')
        
        grid2 = ttk.Frame(scrollable_frame, style='Panel.TFrame')
        grid2.pack(fill='x', pady=5)
        
        r3 = ttk.Frame(grid2, style='Panel.TFrame')
        r3.pack(fill='x', pady=5)
        cash_color = "#10B981" if data['cash_flow'] >= 0 else "#EF4444"
        kpi_card(r3, "CASH FLOW", f"Rs{data['cash_flow']:,.2f}", cash_color, "💰",
                "Payments in - out").pack(side='left', fill='x', expand=True, padx=(0, 10))
        kpi_card(r3, "RECEIVABLES", f"Rs{data['receivables']:,.2f}", "#F59E0B", "📥",
                "Customer outstanding").pack(side='left', fill='x', expand=True, padx=(0, 10))
        kpi_card(r3, "PAYABLES", f"Rs{data['payables']:,.2f}", "#EF4444", "📤",
                "Supplier outstanding").pack(side='left', fill='x', expand=True)
        
        # Section 3: Top Performers
        ttk.Label(scrollable_frame, text="🏆 Top Performers", font=("Segoe UI", 14, "bold")).pack(pady=(20, 10), anchor='w')
        
        performers_frame = ttk.Frame(scrollable_frame, style='Panel.TFrame')
        performers_frame.pack(fill='x', pady=5)
        
        # Top Customers
        cust_frame = ttk.LabelFrame(performers_frame, text="Top 5 Customers by Revenue", style='Panel.TFrame', padding=15)
        cust_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        if data['top_customers']:
            for idx, cust in enumerate(data['top_customers'], 1):
                ttk.Label(cust_frame, text=f"{idx}. {cust['name']}: Rs{cust['total']:,.2f}",
                         foreground=FG_COLOR, background=PANEL_BG).pack(anchor='w', pady=2)
        else:
            ttk.Label(cust_frame, text="No data available", foreground='#64748B', background=PANEL_BG).pack()
        
        # Top Products
        prod_frame = ttk.LabelFrame(performers_frame, text="Top 5 Products by Quantity Sold", style='Panel.TFrame', padding=15)
        prod_frame.pack(side='left', fill='both', expand=True)
        
        if data['top_products']:
            for idx, prod in enumerate(data['top_products'], 1):
                ttk.Label(prod_frame, text=f"{idx}. {prod['name']}: {int(prod['qty'])} units (Rs{prod['revenue']:,.2f})",
                         foreground=FG_COLOR, background=PANEL_BG).pack(anchor='w', pady=2)
        else:
            ttk.Label(prod_frame, text="No data available", foreground='#64748B', background=PANEL_BG).pack()
        
        # Section 4: Inventory Status
        ttk.Label(scrollable_frame, text="📦 Inventory Status", font=("Segoe UI", 14, "bold")).pack(pady=(20, 10), anchor='w')
        
        inv_frame = ttk.Frame(scrollable_frame, style='Card.TFrame', padding=15)
        inv_frame.pack(fill='x', pady=5)
        
        inv_info = ttk.Frame(inv_frame, style='Card.TFrame')
        inv_info.pack(fill='x')
        
        ttk.Label(inv_info, text=f"💎 Total Inventory Value: Rs{data['inventory_value']:,.2f}",
                 font=("Segoe UI", 11, "bold"), foreground=ACCENT, background=PANEL_BG).pack(anchor='w', pady=5)
        
        if data['low_stock_count'] > 0:
            ttk.Label(inv_info, text=f"⚠️ Low Stock Alert: {data['low_stock_count']} products below 100 units",
                     font=("Segoe UI", 10), foreground="#F59E0B", background=PANEL_BG).pack(anchor='w', pady=5)
        else:
            ttk.Label(inv_info, text="✅ All products have adequate stock",
                     font=("Segoe UI", 10), foreground="#10B981", background=PANEL_BG).pack(anchor='w', pady=5)
