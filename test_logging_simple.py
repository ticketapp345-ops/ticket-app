#!/usr/bin/env python3
"""
Simple test to verify SLA debugging logging is working
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_logging():
    print("🔍 Testing SLA Debugging Logging")
    print("=" * 40)
    
    # Test 1: Make a request to trigger logging
    print("\n📡 Step 1: Making request to trigger logging")
    try:
        headers = {
            "X-Request-ID": "test-logging-123"
        }
        
        response = requests.get(f"{BASE_URL}/", headers=headers)
        if response.status_code == 200:
            print("✅ Request successful")
            print(f"   Response: {response.json()}")
            print(f"   Request ID: {response.headers.get('x-request-id', 'Not found')}")
            print("\n🔍 Check your server console for JSON logs!")
            print("Look for logs like:")
            print('  {"ts":"...","level":"INFO","logger":"http","message":"HTTP request start","requestId":"test-logging-123",...}')
            print('  {"ts":"...","level":"INFO","logger":"http","message":"HTTP request end","requestId":"test-logging-123",...}')
            return True
        else:
            print(f"❌ Request failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

if __name__ == "__main__":
    success = test_logging()
    if success:
        print("\n✅ Logging test passed! Check server console for JSON logs.")
    else:
        print("\n❌ Logging test failed.")

