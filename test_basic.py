#!/usr/bin/env python3
"""
Basic test script to check if core modules can be imported
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path
current_dir = Path(__file__).parent
src_dir = current_dir / "src"
sys.path.insert(0, str(src_dir))

def test_imports():
    """Test basic imports"""
    print("🧪 Testing basic imports...")
    
    try:
        print("  ✓ Testing qrcode import...")
        import qrcode
        try:
            print(f"    qrcode version: {qrcode.__version__}")
        except AttributeError:
            print(f"    qrcode imported (version info not available)")
        
        # Test basic QR code generation
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data("https://example.com")
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        print("    ✓ Basic QR code generation works")
        
    except Exception as e:
        print(f"    ❌ QR code import/test failed: {e}")
        return False
    
    try:
        print("  ✓ Testing config import...")
        from config.settings import Config
        print("    ✓ Config imported successfully")
        
    except Exception as e:
        print(f"    ❌ Config import failed: {e}")
        return False
    
    try:
        print("  ✓ Testing core modules...")
        from raffle.raffle_manager import RaffleManager
        from raffle.email_service import EmailService
        from raffle.google_sheets_service import GoogleSheetsService
        from raffle.qr_generator import QRCodeGenerator
        print("    ✓ Core modules imported successfully")
        
    except Exception as e:
        print(f"    ❌ Core modules import failed: {e}")
        return False
    
    print("✅ All basic imports successful!")
    return True

def test_minimal_functionality():
    """Test minimal functionality without external dependencies"""
    print("\n🧪 Testing minimal functionality...")
    
    try:
        from config.settings import Config
        from raffle.raffle_manager import RaffleManager
        from raffle.qr_generator import QRCodeGenerator
        
        # Create config (will use defaults)
        config = Config()
        print("  ✓ Config created")
        
        # Create raffle manager
        raffle_manager = RaffleManager(config)
        print("  ✓ Raffle manager created")
        
        # Test adding a participant
        participant_data = {
            'email': 'test@example.com',
            'name': 'Test User',
            'phone': '555-1234'
        }
        ticket_id = raffle_manager.add_participant(participant_data)
        print(f"  ✓ Participant added with ticket: {ticket_id}")
        
        # Test statistics
        stats = raffle_manager.get_statistics()
        print(f"  ✓ Statistics: {stats}")
        
        # Test QR generator (basic)
        qr_gen = QRCodeGenerator(config)
        print("  ✓ QR generator created")
        
        print("✅ Basic functionality works!")
        return True
        
    except Exception as e:
        print(f"❌ Functionality test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Running basic tests for Raffle Platform...\n")
    
    imports_ok = test_imports()
    if imports_ok:
        test_minimal_functionality()
    
    print("\n🎯 Test complete!")