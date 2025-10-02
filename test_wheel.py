#!/usr/bin/env python3
"""
Test script for the raffle wheel functionality
"""

import requests
import json
import time

def test_wheel_functionality():
    """Test the wheel API endpoints"""
    base_url = "http://localhost:5000"
    
    print("🎰 Testing FlexPrice Raffle Wheel Functionality")
    print("=" * 50)
    
    # Test health check
    print("1. Testing health check...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return
    
    # Test participants API
    print("\n2. Testing participants API...")
    try:
        response = requests.get(f"{base_url}/api/participants")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                participants = data['participants']
                print(f"✅ Found {len(participants)} eligible participants")
                for i, participant in enumerate(participants[:3]):  # Show first 3
                    print(f"   - {participant['name']} (Ticket: {participant['ticket_id']})")
                if len(participants) > 3:
                    print(f"   ... and {len(participants) - 3} more")
            else:
                print(f"❌ Participants API failed: {data['message']}")
        else:
            print(f"❌ Participants API failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Participants API failed: {e}")
    
    # Test wheel page
    print("\n3. Testing wheel page...")
    try:
        response = requests.get(f"{base_url}/wheel")
        if response.status_code == 200:
            print("✅ Wheel page accessible")
            if "FlexPrice" in response.text:
                print("✅ FlexPrice branding found")
            if "wheel" in response.text.lower():
                print("✅ Wheel component found")
        else:
            print(f"❌ Wheel page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Wheel page failed: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 Wheel is ready for projection!")
    print("📱 Access the wheel at: http://localhost:5000/wheel")
    print("🎮 Use SPACEBAR to spin, R to reset")
    print("🖥️  Perfect for full-screen projection!")

if __name__ == "__main__":
    test_wheel_functionality()
