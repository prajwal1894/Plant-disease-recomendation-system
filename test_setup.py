"""
System validation script to check if all dependencies and files are ready
Run: python test_setup.py
"""

import os
import sys
import json
from pathlib import Path

def check_python_version():
    """Check Python version"""
    print("\n[1] Checking Python version...")
    version = sys.version_info
    required_version = (3, 8)
    
    if version >= required_version:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} (Required: >= 3.8)")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor} is too old (Required: >= 3.8)")
        return False


def check_dependencies():
    """Check if all required packages are installed"""
    print("\n[2] Checking dependencies...")
    
    required_packages = {
        'fastapi': 'FastAPI',
        'uvicorn': 'Uvicorn',
        'tensorflow': 'TensorFlow',
        'PIL': 'Pillow',
        'cv2': 'OpenCV',
        'numpy': 'NumPy',
    }
    
    all_installed = True
    for package, name in required_packages.items():
        try:
            __import__(package)
            print(f"✅ {name}")
        except ImportError:
            print(f"❌ {name} - NOT INSTALLED")
            all_installed = False
    
    if all_installed:
        print("\n✅ All dependencies installed!")
    else:
        print("\n❌ Some dependencies are missing!")
        print("Run: pip install -r requirements.txt")
    
    return all_installed


def check_files():
    """Check if required files exist"""
    print("\n[3] Checking required files...")
    
    required_files = {
        'app.py': 'FastAPI application',
        'classes.json': 'Class labels',
        'model.h5': 'Trained model',
        'static/index.html': 'Frontend UI',
    }
    
    all_exist = True
    for filepath, description in required_files.items():
        if os.path.exists(filepath):
            file_size = os.path.getsize(filepath)
            if file_size > 1024 * 1024:  # Convert to MB
                file_size_str = f"{file_size / (1024 * 1024):.1f} MB"
            else:
                file_size_str = f"{file_size / 1024:.1f} KB"
            print(f"✅ {filepath} ({file_size_str}) - {description}")
        else:
            print(f"❌ {filepath} - NOT FOUND")
            all_exist = False
    
    return all_exist


def check_classes_json():
    """Validate classes.json structure"""
    print("\n[4] Validating classes.json...")
    
    try:
        with open('classes.json', 'r') as f:
            classes = json.load(f)
        
        if isinstance(classes, dict):
            num_classes = len(classes)
            if num_classes == 34:
                print(f"✅ Classes file valid - {num_classes} classes found")
                return True
            else:
                print(f"⚠️  Found {num_classes} classes (expected 34)")
                return True
        else:
            print("❌ Classes file format is invalid (should be JSON dict)")
            return False
    except Exception as e:
        print(f"❌ Error reading classes.json: {e}")
        return False


def check_model():
    """Check model file validity"""
    print("\n[5] Checking model file...")
    
    if os.path.exists('model.h5'):
        size_mb = os.path.getsize('model.h5') / (1024 * 1024)
        print(f"✅ model.h5 found ({size_mb:.1f} MB)")
        
        try:
            import tensorflow as tf
            model = tf.keras.models.load_model('model.h5')
            print(f"✅ Model loaded successfully")
            print(f"   Input shape: {model.input_shape}")
            print(f"   Output shape: {model.output_shape}")
            return True
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False
    else:
        print("❌ model.h5 not found")
        return False


def check_static_files():
    """Check if static files are properly structured"""
    print("\n[6] Checking static files...")
    
    if not os.path.exists('static'):
        print("❌ static directory not found")
        return False
    
    if os.path.exists('static/index.html'):
        size_kb = os.path.getsize('static/index.html') / 1024
        print(f"✅ Frontend HTML ({size_kb:.1f} KB)")
        return True
    else:
        print("❌ static/index.html not found")
        return False


def main():
    """Run all checks"""
    print("\n" + "="*60)
    print("🌿 PLANT DISEASE CLASSIFIER - SYSTEM VALIDATION")
    print("="*60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Required Files", check_files),
        ("Classes Configuration", check_classes_json),
        ("Model File", check_model),
        ("Static Files", check_static_files),
    ]
    
    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"\n❌ Unexpected error in {name}: {e}")
            results[name] = False
    
    # Summary
    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:10} {name}")
    
    print("="*60)
    print(f"\nResult: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 Everything is ready! You can start the server with:")
        print("   py run.bat          (Windows - Easy)")
        print("   python app.py       (Manual)")
        return 0
    else:
        print("\n❌ Please fix the issues above before running the server")
        print("\nQuick fixes:")
        if not results.get("Dependencies"):
            print("  - Run: pip install -r requirements.txt")
        if not results.get("Required Files"):
            print("  - Ensure model.h5 and classes.json exist")
            print("  - Run: python train.py (to train the model)")
        return 1


if __name__ == "__main__":
    exit_code = main()
    input("\nPress Enter to exit...")
    sys.exit(exit_code)
