@echo off
REM Replace edit_payment_transaction method with calendar version
py -c "import re; content = open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\chem_manager.py', 'r', encoding='utf-8').read(); new_method = open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\updated_edit_payment_calendar.py', 'r', encoding='utf-8').read(); pattern = r'    def edit_payment_transaction\(self, payment_id\):.*?(?=\n    def |\nclass |\Z)'; new_content = re.sub(pattern, new_method.rstrip(), content, flags=re.DOTALL); open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\chem_manager.py', 'w', encoding='utf-8').write(new_content); print('SUCCESS')"
echo Done!
