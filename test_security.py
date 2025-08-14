#!/usr/bin/env python3

import requests
import json
import time

BASE_URL = "http://localhost:8000/api"

def test_security_features():
    print(" Testing Security Features...")
    
    # Test 1: Unauthenticated access to protected endpoint
    print("\n1. Testing unauthenticated access...")
    try:
        response = requests.get(f"{BASE_URL}/documents/")
        if response.status_code == 401:
            print(" Protected endpoint correctly requires authentication")
        else:
            print(f" Protected endpoint should require authentication, got {response.status_code}")
    except Exception as e:
        print(f" Error testing unauthenticated access: {e}")
    
    # Test 2: Registration
    print("\n2. Testing user registration...")
    try:
        register_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpassword123"
        }
        response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
        if response.status_code == 200:
            print(" User registration successful")
        else:
            print(f" User registration failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f" Error testing registration: {e}")
    
    # Test 3: Login
    print("\n3. Testing user login...")
    try:
        login_data = {
            "username": "testuser",
            "password": "testpassword123"
        }
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        if response.status_code == 200:
            print(" User login successful")
            token_data = response.json()
            access_token = token_data.get("access_token")
            refresh_token = token_data.get("refresh_token")
            
            if access_token and refresh_token:
                print(" Access and refresh tokens received")
            else:
                print(" Missing tokens in response")
        else:
            print(f" User login failed: {response.status_code} - {response.text}")
            return
    except Exception as e:
        print(f" Error testing login: {e}")
        return
    
    # Test 4: Authenticated access to protected endpoint
    print("\n4. Testing authenticated access...")
    try:
        headers = {"Authorization": f"Bearer {access_token}"}
        response = requests.get(f"{BASE_URL}/documents/", headers=headers)
        if response.status_code == 200:
            print("✅ Authenticated access successful")
        else:
            print(f"❌ Authenticated access failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Error testing authenticated access: {e}")
    
    # Test 5: Rate limiting (simulate multiple requests)
    print("\n5. Testing rate limiting...")
    try:
        headers = {"Authorization": f"Bearer {access_token}"}
        responses = []
        for i in range(5):
            response = requests.get(f"{BASE_URL}/query/suggestions", headers=headers)
            responses.append(response.status_code)
            time.sleep(0.1)
        
        if 429 in responses:
            print("✅ Rate limiting is working")
        else:
            print("⚠️  Rate limiting may not be working (no 429 responses)")
    except Exception as e:
        print(f"❌ Error testing rate limiting: {e}")
    
    # Test 6: Token refresh
    print("\n6. Testing token refresh...")
    try:
        refresh_data = {"refresh_token": refresh_token}
        response = requests.post(f"{BASE_URL}/auth/refresh", json=refresh_data)
        if response.status_code == 200:
            print("✅ Token refresh successful")
            new_tokens = response.json()
            if new_tokens.get("access_token") and new_tokens.get("refresh_token"):
                print("✅ New tokens received")
            else:
                print("❌ Missing new tokens in response")
        else:
            print(f"❌ Token refresh failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Error testing token refresh: {e}")
    
    # Test 7: Logout
    print("\n7. Testing logout...")
    try:
        logout_data = {"refresh_token": refresh_token}
        response = requests.post(f"{BASE_URL}/auth/logout", json=logout_data)
        if response.status_code == 200:
            print("✅ Logout successful")
        else:
            print(f"❌ Logout failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Error testing logout: {e}")
    
    print("\n🎉 Security feature testing completed!")

if __name__ == "__main__":
    test_security_features()
