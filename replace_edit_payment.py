#!/usr/bin/env python
"""Replace edit_payment_transaction method with updated version"""
import re

# Read main file
with open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\chem_manager.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Read new method
with open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\updated_edit_payment.py', 'r', encoding='utf-8') as f:
    new_method = f.read()

# Find and replace the edit_payment_transaction method
# Pattern matches from the method definition to the next method or class
pattern = r'    def edit_payment_transaction\(self, payment_id\):.*?(?=\n    def |\nclass |\Z)'

# Replace
new_content = re.sub(pattern, new_method.rstrip(), content, flags=re.DOTALL)

# Write back
with open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\chem_manager.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("SUCCESS: edit_payment_transaction method updated")
