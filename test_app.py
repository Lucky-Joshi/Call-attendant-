#!/usr/bin/env python3
"""
Test script for the Call Attendant application
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test the health check endpoint"""
    print("Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"Response: {response.json()}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {e}")

def test_whitelist_management():
    """Test whitelist management endpoints"""
    print("\nTesting whitelist management...")
    
    # Test getting current whitelist
    try:
        response = requests.get(f"{BASE_URL}/whitelist")
        if response.status_code == 200:
            print("✅ Get whitelist passed")
            print(f"Current whitelist: {response.json()}")
        else:
            print(f"❌ Get whitelist failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Get whitelist error: {e}")
    
    # Test adding a contact
    test_contact = {
        "name": "Test Contact",
        "number": "+1555123456",
        "description": "Test contact for automated testing"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/whitelist",
            json=test_contact,
            headers={"Content-Type": "application/json"}
        )
        if response.status_code == 200:
            print("✅ Add contact passed")
            print(f"Added contact: {response.json()}")
        else:
            print(f"❌ Add contact failed: {response.status_code}")
            print(f"Response: {response.text}")
    except Exception as e:
        print(f"❌ Add contact error: {e}")

def test_voice_webhook():
    """Test the voice webhook endpoint"""
    print("\nTesting voice webhook...")
    
    # Test with whitelisted number
    whitelisted_data = {
        "From": "+1555123456",  # This should be in whitelist
        "To": "+1987654321",
        "CallSid": "test_call_123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/voice", data=whitelisted_data)
        if response.status_code == 200:
            print("✅ Voice webhook (whitelisted) passed")
            print(f"TwiML Response: {response.text}")
        else:
            print(f"❌ Voice webhook (whitelisted) failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Voice webhook (whitelisted) error: {e}")
    
    # Test with non-whitelisted number
    non_whitelisted_data = {
        "From": "+1555999999",  # This should not be in whitelist
        "To": "+1987654321",
        "CallSid": "test_call_456"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/voice", data=non_whitelisted_data)
        if response.status_code == 200:
            print("✅ Voice webhook (non-whitelisted) passed")
            print(f"TwiML Response: {response.text}")
        else:
            print(f"❌ Voice webhook (non-whitelisted) failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Voice webhook (non-whitelisted) error: {e}")

def main():
    """Run all tests"""
    print("🚀 Starting Call Attendant Tests")
    print("=" * 50)
    
    # Wait a moment for server to be ready
    print("Waiting for server to be ready...")
    time.sleep(2)
    
    test_health_check()
    test_whitelist_management()
    test_voice_webhook()
    
    print("\n" + "=" * 50)
    print("🏁 Tests completed!")

if __name__ == "__main__":
    main()
