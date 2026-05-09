#!/usr/bin/env python
"""Insert edit transaction methods into chem_manager.py"""

# Read the main file
with open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\chem_manager.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Read the methods to insert
with open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\ledger_edit_methods.py', 'r', encoding='utf-8') as f:
    methods = f.read()

# Find the insertion point (before export_ledger_pdf method)
insertion_marker = '    def export_ledger_pdf(self):'
insertion_index = content.find(insertion_marker)

if insertion_index == -1:
    print("ERROR: Could not find insertion point")
    exit(1)

# Insert the methods
new_content = content[:insertion_index] + '\n' + methods + '\n\n' + content[insertion_index:]

# Write back to file
with open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\chem_manager.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("SUCCESS: Methods inserted successfully")
