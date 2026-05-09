    def show_context_menu(self, event):
        """Show context menu on right-click"""
        item = self.ledger_tree.identify_row(event.y)
        if not item:
            return
        values = self.ledger_tree.item(item, 'values')
        if values and values[1] == 'OPENING':
            return
        if item not in self.transaction_metadata:
            return
        self.ledger_tree.selection_set(item)
        menu = tk.Menu(self.top, tearoff=0, bg=PANEL_BG, fg=FG_COLOR, activebackground=BTN_BG, activeforeground='white')
        menu.add_command(label="✏️ Edit Transaction", command=lambda: self.edit_transaction(item))
        menu.add_command(label="🗑️ Delete Transaction", command=lambda: self.delete_transaction(item))
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def edit_transaction(self, item_id):
        """Edit the selected transaction"""
        metadata = self.transaction_metadata.get(item_id)
        if not metadata:
            return
        trans_type = metadata['trans_type']
        trans_id = metadata['trans_id']
        if trans_type in ['Sale', 'Purchase']:
            self.edit_sale_transaction(trans_id)
        elif trans_type == 'Payment':
            self.edit_payment_transaction(trans_id)

    def edit_sale_transaction(self, sale_id):
        """Open dialog to edit a sale transaction"""
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM sales WHERE id=?", (sale_id,))
        sale = cur.fetchone()
        if not sale:
            conn.close()
            messagebox.showerror("Error", "Sale not found")
            return
        cur.execute("SELECT si.*, p.name as product_name FROM sales_items si LEFT JOIN products p ON si.product_id = p.id WHERE si.sale_id=?", (sale_id,))
        items = cur.fetchall()
        conn.close()
        dialog = tk.Toplevel(self.top)
        dialog.title("Edit Sale Transaction")
        dialog.geometry("600x500")
        dialog.configure(bg=BG_COLOR)
        dialog.transient(self.top)
        dialog.grab_set()
        main_frame = ttk.Frame(dialog, style='TFrame', padding=20)
        main_frame.pack(fill='both', expand=True)
        ttk.Label(main_frame, text="✏️ Edit Sale Transaction", font=SUBHEADER_FONT, foreground=FG_COLOR).pack(pady=(0, 15))
        ttk.Label(main_frame, text="Note:", foreground=FG_COLOR).pack(anchor='w')
        note_entry = ttk.Entry(main_frame, width=50)
        note_entry.insert(0, sale['note'] or '')
        note_entry.pack(fill='x', pady=(0, 15))
        items_frame = ttk.LabelFrame(main_frame, text="Sale Items", style='Panel.TFrame', padding=10)
        items_frame.pack(fill='both', expand=True, pady=(0, 15))
        items_text = tk.Text(items_frame, height=10, bg=ENTRY_BG, fg=FG_COLOR, font=BASE_FONT, wrap='word')
        items_text.pack(fill='both', expand=True)
        items_info = "Current Items:\n\n"
        for item in items:
            items_info += f"• {item['product_name']} - Qty: {item['qty']}, Rate: Rs{item['rate']:,.2f}, Amount: Rs{item['amount']:,.2f}\n"
        items_info += f"\n📝 Note: To modify items, please delete this sale and create a new one.\nYou can only edit the note here."
        items_text.insert('1.0', items_info)
        items_text.config(state='disabled')
        btn_frame = ttk.Frame(main_frame, style='TFrame')
        btn_frame.pack(fill='x', pady=(10, 0))
        def save_changes():
            new_note = note_entry.get().strip()
            try:
                update_sale(sale_id, new_note=new_note if new_note else None)
                messagebox.showinfo("Success", "Sale updated successfully!")
                dialog.destroy()
                self.refresh_ledger()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update sale: {str(e)}")
        ttk.Button(btn_frame, text="💾 Save Changes", command=save_changes, style='Primary.TButton').pack(side='right')
        ttk.Button(btn_frame, text="✖ Cancel", command=dialog.destroy, style='Secondary.TButton').pack(side='right', padx=(0, 10))

    def edit_payment_transaction(self, payment_id):
        """Open dialog to edit a payment transaction"""
        conn = get_conn()
        cur = conn.cursor()
        table = "customer_payments" if self.is_customer else "supplier_payments"
        cur.execute(f"SELECT * FROM {table} WHERE id=?", (payment_id,))
        payment = cur.fetchone()
        conn.close()
        if not payment:
            messagebox.showerror("Error", "Payment not found")
            return
        dialog = tk.Toplevel(self.top)
        dialog.title("Edit Payment")
        dialog.geometry("400x250")
        dialog.configure(bg=BG_COLOR)
        dialog.transient(self.top)
        dialog.grab_set()
        main_frame = ttk.Frame(dialog, style='TFrame', padding=20)
        main_frame.pack(fill='both', expand=True)
        ttk.Label(main_frame, text="✏️ Edit Payment", font=SUBHEADER_FONT, foreground=FG_COLOR).pack(pady=(0, 15))
        ttk.Label(main_frame, text="Amount:", foreground=FG_COLOR).pack(anchor='w')
        amount_entry = ttk.Entry(main_frame, width=30)
        amount_entry.insert(0, str(payment['amount']))
        amount_entry.pack(fill='x', pady=(0, 10))
        ttk.Label(main_frame, text="Note:", foreground=FG_COLOR).pack(anchor='w')
        note_entry = ttk.Entry(main_frame, width=30)
        note_entry.insert(0, payment['note'] or '')
        note_entry.pack(fill='x', pady=(0, 15))
        btn_frame = ttk.Frame(main_frame, style='TFrame')
        btn_frame.pack(fill='x', pady=(10, 0))
        def save_changes():
            try:
                new_amount = float(amount_entry.get().strip())
                new_note = note_entry.get().strip()
                if new_amount <= 0:
                    messagebox.showerror("Error", "Amount must be greater than 0")
                    return
                conn = get_conn()
                cur = conn.cursor()
                cur.execute(f"UPDATE {table} SET amount=?, note=? WHERE id=?", (new_amount, new_note if new_note else None, payment_id))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Payment updated successfully!")
                dialog.destroy()
                self.refresh_ledger()
            except ValueError:
                messagebox.showerror("Error", "Invalid amount")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update payment: {str(e)}")
        ttk.Button(btn_frame, text="💾 Save Changes", command=save_changes, style='Primary.TButton').pack(side='right')
        ttk.Button(btn_frame, text="✖ Cancel", command=dialog.destroy, style='Secondary.TButton').pack(side='right', padx=(0, 10))

    def delete_transaction(self, item_id):
        """Delete the selected transaction"""
        metadata = self.transaction_metadata.get(item_id)
        if not metadata:
            return
        trans_type = metadata['trans_type']
        trans_id = metadata['trans_id']
        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete this {trans_type.lower()}?\n\nThis action cannot be undone."):
            return
        try:
            if trans_type in ['Sale', 'Purchase']:
                if trans_type == 'Sale':
                    delete_sale(trans_id)
                else:
                    delete_purchase(trans_id)
            elif trans_type == 'Payment':
                conn = get_conn()
                cur = conn.cursor()
                table = "customer_payments" if self.is_customer else "supplier_payments"
                cur.execute(f"DELETE FROM {table} WHERE id=?", (trans_id,))
                conn.commit()
                conn.close()
            messagebox.showinfo("Success", f"{trans_type} deleted successfully!")
            self.refresh_ledger()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete {trans_type.lower()}: {str(e)}")

    def refresh_ledger(self):
        """Refresh the ledger display after editing/deleting"""
        for item in self.ledger_tree.get_children():
            self.ledger_tree.delete(item)
        self.transaction_metadata.clear()
        self.top.destroy()
        LedgerWindow(self.parent_app, self.entity_id, self.is_customer)
