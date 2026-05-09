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
        dialog.geometry("400x320")
        dialog.configure(bg=BG_COLOR)
        dialog.transient(self.top)
        dialog.grab_set()
        main_frame = ttk.Frame(dialog, style='TFrame', padding=20)
        main_frame.pack(fill='both', expand=True)
        ttk.Label(main_frame, text="✏️ Edit Payment", font=SUBHEADER_FONT, foreground=FG_COLOR).pack(pady=(0, 15))
        
        # Date field with calendar picker
        ttk.Label(main_frame, text="Date:", foreground=FG_COLOR).pack(anchor='w')
        payment_date = payment['date'][:10] if payment['date'] else datetime.now().strftime('%Y-%m-%d')
        date_entry = DateEntry(main_frame, width=27, background=PANEL_BG, foreground=FG_COLOR, 
                              borderwidth=1, date_pattern='yyyy-mm-dd', 
                              year=int(payment_date[:4]), month=int(payment_date[5:7]), day=int(payment_date[8:10]))
        date_entry.pack(fill='x', pady=(0, 10))
        
        # Amount field
        ttk.Label(main_frame, text="Amount:", foreground=FG_COLOR).pack(anchor='w')
        amount_entry = ttk.Entry(main_frame, width=30)
        amount_entry.insert(0, str(payment['amount']))
        amount_entry.pack(fill='x', pady=(0, 10))
        
        # Note field
        ttk.Label(main_frame, text="Note:", foreground=FG_COLOR).pack(anchor='w')
        note_entry = ttk.Entry(main_frame, width=30)
        note_entry.insert(0, payment['note'] or '')
        note_entry.pack(fill='x', pady=(0, 15))
        
        btn_frame = ttk.Frame(main_frame, style='TFrame')
        btn_frame.pack(fill='x', pady=(10, 0))
        def save_changes():
            try:
                new_date = date_entry.get_date().strftime('%Y-%m-%d')
                new_amount = float(amount_entry.get().strip())
                new_note = note_entry.get().strip()
                
                if new_amount <= 0:
                    messagebox.showerror("Error", "Amount must be greater than 0")
                    return
                
                conn = get_conn()
                cur = conn.cursor()
                new_datetime = f"{new_date} {payment['date'][11:]}" if len(payment['date']) > 10 else f"{new_date} {datetime.now().strftime('%H:%M:%S')}"
                cur.execute(f"UPDATE {table} SET date=?, amount=?, note=? WHERE id=?", (new_datetime, new_amount, new_note if new_note else None, payment_id))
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
