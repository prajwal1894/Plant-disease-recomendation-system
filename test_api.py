"""
API Testing Script
Test the Plant Disease Classifier API endpoints
Usage: python test_api.py
"""

import requests
import json
import os
import sys
from pathlib import Path

# Configuration
API_BASE = "http://127.0.0.1:8000"
API_ENDPOINTS = {
    "health": f"{API_BASE}/api/health",
    "classes": f"{API_BASE}/api/classes",
    "predict": f"{API_BASE}/api/predict",
    "docs": f"{API_BASE}/docs",
}

class APITester:
    """Test Plant Disease Classifier API"""
    
    def __init__(self):
        self.api_base = API_BASE
        self.session = requests.Session()
        self.tests_passed = 0
        self.tests_failed = 0
    
    def print_header(self, text):
        """Print formatted header"""
        print(f"\n{'='*60}")
        print(f"  {text}")
        print(f"{'='*60}\n")
    
    def print_result(self, test_name, passed, message=""):
        """Print test result"""
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
        if message:
            print(f"     {message}")
        
        if passed:
            self.tests_passed += 1
        else:
            self.tests_failed += 1
    
    def test_connection(self):
        """Test if API is accessible"""
        self.print_header("CONNECTION TEST")
        
        try:
            response = self.session.get(self.api_base, timeout=5)
            self.print_result("API Connection", response.status_code == 200)
        except requests.exceptions.ConnectionError:
            self.print_result("API Connection", False, 
                            f"Cannot connect to {self.api_base}")
            return False
        except Exception as e:
            self.print_result("API Connection", False, str(e))
            return False
        
        return True
    
    def test_health(self):
        """Test health check endpoint"""
        self.print_header("HEALTH CHECK")
        
        try:
            response = self.session.get(API_ENDPOINTS["health"], timeout=5)
            passed = response.status_code == 200
            self.print_result("GET /api/health", passed)
            
            if passed:
                data = response.json()
                print(f"     Status: {data.get('status')}")
                print(f"     Model Loaded: {data.get('model_loaded')}")
                print(f"     Classes: {data.get('total_classes')}")
            
            return passed
        except Exception as e:
            self.print_result("GET /api/health", False, str(e))
            return False
    
    def test_classes(self):
        """Test classes endpoint"""
        self.print_header("CLASSES ENDPOINT")
        
        try:
            response = self.session.get(API_ENDPOINTS["classes"], timeout=5)
            passed = response.status_code == 200
            self.print_result("GET /api/classes", passed)
            
            if passed:
                data = response.json()
                total = data.get("total", 0)
                print(f"     Total Classes: {total}")
                if total > 0:
                    first_classes = list(data.get("classes", {}).values())[:3]
                    print(f"     Sample Classes: {', '.join(first_classes)}")
            
            return passed
        except Exception as e:
            self.print_result("GET /api/classes", False, str(e))
            return False
    
    def test_prediction(self, image_path=None):
        """Test prediction endpoint"""
        self.print_header("PREDICTION ENDPOINT")
        
        # Find a test image if not provided
        if image_path is None:
            test_images = [
                "test.jpg", "test.png", 
                "static/test.jpg", "static/test.png"
            ]
            
            for img in test_images:
                if os.path.exists(img):
                    image_path = img
                    break
        
        if image_path is None:
            self.print_result(
                "POST /api/predict", False,
                "No test image found. Provide an image file for testing."
            )
            return False
        
        try:
            with open(image_path, 'rb') as f:
                files = {'file': f}
                response = self.session.post(
                    API_ENDPOINTS["predict"],
                    files=files,
                    timeout=30
                )
            
            passed = response.status_code == 200
            self.print_result("POST /api/predict", passed)
            
            if passed:
                data = response.json()
                result = data.get("result", {})
                pred_class = result.get("predicted_class", "Unknown")
                confidence = result.get("confidence", 0)
                print(f"     Prediction: {pred_class}")
                print(f"     Confidence: {confidence:.2%}")
                print(f"     Time: {data.get('processing_time_ms', 'N/A')} ms")
            else:
                print(f"     Status: {response.status_code}")
                print(f"     Response: {response.text[:200]}")
            
            return passed
        except FileNotFoundError:
            self.print_result("POST /api/predict", False,
                            f"Image file not found: {image_path}")
            return False
        except Exception as e:
            self.print_result("POST /api/predict", False, str(e))
            return False
    
    def test_documentation(self):
        """Test if API documentation is available"""
        self.print_header("DOCUMENTATION")
        
        docs_available = self.session.head(API_ENDPOINTS["docs"]).status_code == 200
        self.print_result(
            "API Documentation (Swagger UI)",
            docs_available,
            f"Available at: {API_ENDPOINTS['docs']}"
        )
        
        return docs_available
    
    def run_all_tests(self):
        """Run all tests"""
        print("\n" + "="*60)
        print("🌿 PLANT DISEASE CLASSIFIER - API TEST SUITE")
        print("="*60)
        print(f"Testing API at: {self.api_base}\n")
        
        # Run tests in sequence
        if not self.test_connection():
            print("\n❌ Cannot connect to API. Make sure the server is running:")
            print(f"   python app.py")
            return False
        
        self.test_health()
        self.test_classes()
        self.test_prediction()
        self.test_documentation()
        
        # Summary
        self.print_header("TEST SUMMARY")
        total = self.tests_passed + self.tests_failed
        print(f"Total Tests: {total}")
        print(f"✅ Passed: {self.tests_passed}")
        print(f"❌ Failed: {self.tests_failed}")
        print(f"Success Rate: {self.tests_passed/total*100:.1f}%\n")
        
        return self.tests_failed == 0


def main():
    """Main test execution"""
    tester = APITester()
    
    # Check if test image provided as argument
    image_path = sys.argv[1] if len(sys.argv) > 1 else None
    
    try:
        success = tester.run_all_tests()
        
        if image_path:
            print("\n" + "="*60)
            print("Running prediction test with provided image...")
            print("="*60)
            tester.test_prediction(image_path)
        
        return 0 if success else 1
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    try:
        exit_code = main()
        input("\nPress Enter to exit...")
        exit(exit_code)
    except KeyboardInterrupt:
        exit(1)
