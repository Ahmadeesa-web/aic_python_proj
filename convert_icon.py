from PIL import Image
import os

try:
    img = Image.open("new_logo.jpg")
    img.save("app_icon.ico", format='ICO', sizes=[(256, 256)])
    print("Successfully converted to app_icon.ico")
    
    # Also update the company_logo.jpg
    if os.path.exists("company_logo.jpg"):
        os.remove("company_logo.jpg")
    img.save("company_logo.jpg")
    print("Updated company_logo.jpg")
    
except Exception as e:
    print(f"Error: {e}")
