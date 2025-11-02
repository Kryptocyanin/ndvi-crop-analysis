"""
Setup script for NDVI Crop Health Monitoring Application
"""

import os
import subprocess
import sys

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_dependencies():
    """Install required Python packages"""
    print("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("Error: Failed to install dependencies")
        sys.exit(1)

def create_directories():
    """Create necessary directories"""
    directories = ['uploads', 'results', 'models']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created directory: {directory}/")

def main():
    """Main setup function"""
    print("=" * 50)
    print("NDVI Crop Health Monitoring - Setup")
    print("=" * 50)
    print()
    
    check_python_version()
    create_directories()
    install_dependencies()
    
    print()
    print("=" * 50)
    print("Setup completed successfully!")
    print("=" * 50)
    print()
    print("To start the application, run:")
    print("  python app.py")
    print()
    print("Then open your browser and navigate to:")
    print("  http://localhost:5000")
    print()

if __name__ == "__main__":
    main()

