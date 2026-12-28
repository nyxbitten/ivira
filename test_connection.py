"""
Test LM Studio gRPC connection
"""
import requests
import sys

def test_connection(port=56883):
    """Test connection to LM Studio"""
    print(f"Testing LM Studio on port {port}...")
    print("-" * 40)
    
    # Try different endpoints
    endpoints = [
        "http://localhost:3000",
        f"http://localhost:{port}",
    ]
    
    for url in endpoints:
        try:
            response = requests.get(url, timeout=5)
            print(f"✅ Connection successful: {url}")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return True
        except requests.exceptions.ConnectionError as e:
            print(f"❌ Connection failed: {url}")
            print(f"   Error: {e}")
            print()
    
    return False

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 56883
    success = test_connection(port)
    sys.exit(0 if success else 1)