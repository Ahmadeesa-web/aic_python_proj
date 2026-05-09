@echo off
REM Backup the original file
copy "c:\Users\Eesa\Desktop\spotify clone\chemical.py\chem_manager.py" "c:\Users\Eesa\Desktop\spotify clone\chemical.py\chem_manager_backup.py"

REM Use Python to insert the methods
py -c "import sys; main_file = r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\chem_manager.py'; methods_file = r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\ledger_edit_methods.py'; main_content = open(main_file, 'r', encoding='utf-8').read(); methods_content = open(methods_file, 'r', encoding='utf-8').read(); marker = '    def export_ledger_pdf(self):'; idx = main_content.find(marker); new_content = main_content[:idx] + '\n' + methods_content + '\n\n' + main_content[idx:]; open(main_file, 'w', encoding='utf-8').write(new_content); print('SUCCESS: Methods inserted')"

echo Done!
