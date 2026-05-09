"""
Build Script for Chemical Management System
This script creates a standalone executable using PyInstaller
"""

import os
import subprocess
import shutil
from datetime import datetime

# Configuration
APP_NAME = "ChemicalManager"
MAIN_FILE = "chem_manager.py"
ICON_FILE = "company_logo.jpeg"
VERSION = "1.0.0"

# PyInstaller options
PYINSTALLER_OPTIONS = [
    "--name", APP_NAME,
    "--onefile",
    "--windowed",
    "--clean",
]

# Add icon if available
if os.path.exists(ICON_FILE):
    PYINSTALLER_OPTIONS.extend(["--add-data", f"{ICON_FILE};."])

def main():
    print("=" * 60)
    print(f"Building {APP_NAME} v{VERSION}")
    print("=" * 60)
    
    # Check if PyInstaller is installed
    print("\n[1/5] Checking PyInstaller...")
    try:
        import PyInstaller
        print("OK PyInstaller found")
    except ImportError:
        print("X PyInstaller not found. Installing...")
        subprocess.run(["pip", "install", "pyinstaller"], check=True)
        print("OK PyInstaller installed")
    
    # Check if main file exists
    print("\n[2/5] Checking main file...")
    if not os.path.exists(MAIN_FILE):
        print(f"X Error: {MAIN_FILE} not found!")
        return
    print(f"OK Found {MAIN_FILE}")
    
    # Build the executable
    print("\n[3/5] Building executable...")
    import sys
    cmd = [sys.executable, "-m", "PyInstaller"] + PYINSTALLER_OPTIONS + [MAIN_FILE]
    print(f"Running: {' '.join(cmd)}")
    
    result = subprocess.run(cmd)
    
    if result.returncode != 0:
        print("X Build failed!")
        return
    
    print("OK Build successful!")
    
    # Check output
    print("\n[4/5] Checking output...")
    exe_path = os.path.join("dist", f"{APP_NAME}.exe")
    if os.path.exists(exe_path):
        size_mb = os.path.getsize(exe_path) / (1024 * 1024)
        print(f"OK Executable created: {exe_path}")
        print(f"  Size: {size_mb:.2f} MB")
    else:
        print("X Executable not found!")
        return
    
    # Create distribution folder
    print("\n[5/5] Creating distribution package...")
    dist_folder = f"{APP_NAME}_v{VERSION}"
    if os.path.exists(dist_folder):
        shutil.rmtree(dist_folder)
    os.makedirs(dist_folder)
    
    # Copy executable
    shutil.copy(exe_path, dist_folder)
    
    # Copy logo if exists
    if os.path.exists(ICON_FILE):
        shutil.copy(ICON_FILE, dist_folder)
    
    # Create README
    with open(os.path.join(dist_folder, "README.txt"), "w") as f:
        f.write(f"""Chemical Business Manager v{VERSION}
        
Installation:
1. Copy this folder anywhere on your computer
2. Double-click {APP_NAME}.exe to run the application
3. The database file (chem_manager.db) will be created automatically

Features:
- Customer Management
- Sales Tracking
- Inventory Management
- Purchase Management
- Reports & Analytics
- Database Backup/Restore

For support or questions, contact your administrator.

Built on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
""")
    
    print(f"OK Distribution package created: {dist_folder}/")
    print("\n" + "=" * 60)
    print("BUILD COMPLETE!")
    print("=" * 60)
    print(f"\nYour application is ready in: {dist_folder}/")
    print(f"Executable: {dist_folder}/{APP_NAME}.exe")
    print("\nYou can now:")
    print("1. Run the executable to test it")
    print("2. Copy the folder to another PC")
    print("3. Create a shortcut on your desktop")

if __name__ == "__main__":
    main()
