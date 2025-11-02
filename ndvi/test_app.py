"""
Simple test script to verify the application setup
"""
import sys
import os

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    try:
        import flask
        print("[OK] Flask imported successfully")
    except ImportError as e:
        print(f"[FAIL] Flask import failed: {e}")
        return False
    
    try:
        import tensorflow as tf
        print("[OK] TensorFlow imported successfully")
    except ImportError as e:
        print(f"[FAIL] TensorFlow import failed: {e}")
        return False
    
    try:
        import cv2
        print("[OK] OpenCV imported successfully")
    except ImportError as e:
        print(f"[FAIL] OpenCV import failed: {e}")
        return False
    
    try:
        import numpy
        print("[OK] NumPy imported successfully")
    except ImportError as e:
        print(f"[FAIL] NumPy import failed: {e}")
        return False
    
    try:
        from PIL import Image
        print("[OK] Pillow imported successfully")
    except ImportError as e:
        print(f"[FAIL] Pillow import failed: {e}")
        return False
    
    return True

def test_directories():
    """Test if required directories exist"""
    print("\nTesting directory structure...")
    directories = ['static', 'uploads', 'results', 'models']
    for directory in directories:
        if os.path.exists(directory):
            print(f"[OK] Directory '{directory}' exists")
        else:
            print(f"[FAIL] Directory '{directory}' does not exist")
            return False
    return True

def test_static_files():
    """Test if required static files exist"""
    print("\nTesting static files...")
    static_files = ['index.html', 'styles.css', 'app.js']
    for file in static_files:
        filepath = os.path.join('static', file)
        if os.path.exists(filepath):
            print(f"[OK] Static file '{file}' exists")
        else:
            print(f"[FAIL] Static file '{file}' does not exist")
            return False
    return True

def test_app_file():
    """Test if app.py exists"""
    print("\nTesting application files...")
    if os.path.exists('app.py'):
        print("[OK] app.py exists")
    else:
        print("[FAIL] app.py does not exist")
        return False
    return True

def main():
    """Run all tests"""
    print("=" * 50)
    print("NDVI Crop Health Monitoring - Setup Test")
    print("=" * 50)
    
    all_passed = True
    all_passed = test_imports() and all_passed
    all_passed = test_directories() and all_passed
    all_passed = test_static_files() and all_passed
    all_passed = test_app_file() and all_passed
    
    print("\n" + "=" * 50)
    if all_passed:
        print("[SUCCESS] All tests passed! Application is ready to run.")
        print("Run 'python app.py' to start the server.")
    else:
        print("[ERROR] Some tests failed. Please install dependencies:")
        print("  pip install -r requirements.txt")
    print("=" * 50)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())

