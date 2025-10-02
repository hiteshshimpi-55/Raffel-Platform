#!/usr/bin/env python3
"""
Test script to verify email templates work correctly
"""
import os
import sys
from dotenv import load_dotenv

# Add the src directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

load_dotenv()

from config.settings import Config
from raffle.email_service import EmailService

def test_templates():
    """Test that all email templates work correctly"""
    try:
        config = Config()
        email_service = EmailService(config)
        
        print("=== Testing Email Templates ===")
        
        # Test participant data
        participant = {
            'email': 'test@example.com',
            'name': 'John Doe',
            'ticket_id': 'TEST123',
            'entry_time': '2025-09-26T21:00:00'
        }
        
        # Test winner data
        winner = {
            'email': 'winner@example.com',
            'name': 'Jane Smith',
            'ticket_id': 'WIN456',
            'entry_time': '2025-09-26T20:00:00',
            'win_time': '2025-09-26T21:30:00'
        }
        
        print("\n1. Testing Ticket Confirmation Template...")
        success = email_service.send_ticket_confirmation(participant)
        print(f"   Result: {'SUCCESS' if success else 'FAILED'}")
        
        print("\n2. Testing Winner Announcement Template...")
        success = email_service.send_winner_announcement(winner)
        print(f"   Result: {'SUCCESS' if success else 'FAILED'}")
        
        print("\n3. Testing Bulk Notifications Template...")
        participants = [participant, winner]
        results = email_service.send_bulk_notifications(
            participants=participants,
            subject="Test Notification",
            content="Test content"  # This will be overridden by template
        )
        print(f"   Results: {results['success']} sent, {results['failed']} failed")
        
        print("\n✅ All template tests completed!")
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_templates()
