#!/usr/bin/env python
"""Quick test to verify all imports work"""
import sys

print("Testing imports...")
try:
    from flask import Flask
    print("[OK] Flask imported")
except ImportError as e:
    print(f"[FAIL] Flask import failed: {e}")
    sys.exit(1)

try:
    import tensorflow as tf
    print("[OK] TensorFlow imported")
except ImportError as e:
    print(f"[FAIL] TensorFlow import failed: {e}")
    sys.exit(1)

try:
    import cv2
    print("[OK] OpenCV imported")
except ImportError as e:
    print(f"[FAIL] OpenCV import failed: {e}")
    sys.exit(1)

try:
    import numpy as np
    print("[OK] NumPy imported")
except ImportError as e:
    print(f"[FAIL] NumPy import failed: {e}")
    sys.exit(1)

try:
    from PIL import Image
    print("[OK] Pillow imported")
except ImportError as e:
    print(f"[FAIL] Pillow import failed: {e}")
    sys.exit(1)

print("\nAll imports successful!")

