@echo off
REM Replace report methods with enhanced versions
echo Replacing _generate_summary_report...
py -c "import re; content = open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\chem_manager.py', 'r', encoding='utf-8').read(); new_method = open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\enhanced_generate_summary.py', 'r', encoding='utf-8').read(); pattern = r'    def _generate_summary_report\(self, cur, start_date, end_date, period_label\):.*?(?=\n    def |\nclass |\Z)'; new_content = re.sub(pattern, new_method.rstrip(), content, flags=re.DOTALL); open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\chem_manager.py', 'w', encoding='utf-8').write(new_content); print('SUCCESS: _generate_summary_report replaced')"

echo Replacing _render_summary_report...
py -c "import re; content = open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\chem_manager.py', 'r', encoding='utf-8').read(); new_method = open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\enhanced_render_summary.py', 'r', encoding='utf-8').read(); pattern = r'    def _render_summary_report\(self, data, title\):.*?(?=\n    def |\nclass |\Z)'; new_content = re.sub(pattern, new_method.rstrip(), content, flags=re.DOTALL); open(r'c:\Users\Eesa\Desktop\spotify clone\chemical.py\chem_manager.py', 'w', encoding='utf-8').write(new_content); print('SUCCESS: _render_summary_report replaced')"

echo Done!
