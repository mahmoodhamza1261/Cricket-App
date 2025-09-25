#!/usr/bin/env python3
"""
Test script for PCB Cricket Analysis API
Run this script to test all API endpoints
"""

import requests
import json
import time
import sys

API_BASE = "http://localhost:8000"

def test_endpoint(method, endpoint, data=None, expected_status=200):
    """Test an API endpoint"""
    try:
        url = f"{API_BASE}/{endpoint.lstrip('/')}"
        print(f"\n🧪 Testing {method} {url}")
        
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        elif method == "DELETE":
            response = requests.delete(url)
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == expected_status:
            print("✅ PASSED")
            try:
                result = response.json()
                print(f"Response: {json.dumps(result, indent=2)[:200]}...")
                return True, result
            except:
                print(f"Response: {response.text[:200]}...")
                return True, response.text
        else:
            print("❌ FAILED")
            print(f"Expected: {expected_status}, Got: {response.status_code}")
            print(f"Response: {response.text}")
            return False, None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ CONNECTION ERROR: {e}")
        return False, None

def main():
    """Run all tests"""
    print("🏏 PCB Cricket Analysis API Test Suite")
    print("=" * 50)
    
    tests_passed = 0
    tests_total = 0
    
    # Test 1: Health check
    tests_total += 1
    success, _ = test_endpoint("GET", "/health")
    if success:
        tests_passed += 1
    
    # Test 2: Root endpoint
    tests_total += 1
    success, _ = test_endpoint("GET", "/")
    if success:
        tests_passed += 1
    
    # Test 3: Get Pakistan T20 squad
    tests_total += 1
    success, pakistan_squad = test_endpoint("GET", "/players/pakistan-squad/T20")
    if success:
        tests_passed += 1
    
    # Test 4: Get India T20 squad
    tests_total += 1
    success, india_squad = test_endpoint("GET", "/players/team-squad/India/T20")
    if success:
        tests_passed += 1
    
    # Test 5: Get available teams
    tests_total += 1
    success, teams = test_endpoint("GET", "/players/teams")
    if success:
        tests_passed += 1
    
    # Test 6: Validate matchup
    tests_total += 1
    success, validation = test_endpoint("GET", "/matchup/validate/bowler/batsman")
    if success:
        tests_passed += 1
    
    # Test 7: Create matchup
    if pakistan_squad and india_squad:
        tests_total += 1
        matchup_data = {
            "format": "T20",
            "pakistani_player": "Shaheen Afridi",
            "opponent_team": "India", 
            "opponent_player": "Rohit Sharma",
            "user_role": "bowler"
        }
        success, matchup_result = test_endpoint("POST", "/matchup/create", matchup_data)
        if success:
            tests_passed += 1
    
    # Test 8: Get squad comparison
    tests_total += 1
    success, _ = test_endpoint("GET", "/squads/compare/Pakistan/India/T20")
    if success:
        tests_passed += 1
    
    # Results
    print("\n" + "=" * 50)
    print(f"🧪 Test Results: {tests_passed}/{tests_total} tests passed")
    
    if tests_passed == tests_total:
        print("🎉 All tests passed! The API is working correctly.")
        return True
    else:
        print(f"❌ {tests_total - tests_passed} tests failed. Check the output above.")
        return False

if __name__ == "__main__":
    print("Waiting for API to start...")
    time.sleep(2)  # Give time for API to start
    
    success = main()
    sys.exit(0 if success else 1)