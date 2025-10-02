#!/usr/bin/env python3
"""
Raffle Platform - Main Entry Point

This is the main entry point for the Raffle Platform application.
It initializes and starts the Flask web application with all necessary services.

Usage:
    python main.py

Environment Variables:
    See .env.template for required environment variables.

Author: Assistant
"""

import os
import sys
import logging
from pathlib import Path

# Add src directory to Python path
current_dir = Path(__file__).parent
src_dir = current_dir / "src"
sys.path.insert(0, str(src_dir))

try:
    from raffle.app import app, initialize_app
    from config.settings import Config
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Make sure you're running from the project root directory.")
    sys.exit(1)

def main():
    """Main entry point"""
    print("🎉 Starting Raffle Platform...")
    
    # Check if .env file exists
    env_file = current_dir / ".env"
    if not env_file.exists():
        print("⚠️  Warning: .env file not found!")
        print("Please copy .env.template to .env and configure your settings.")
        print()
        
        # Check if template exists
        template_file = current_dir / ".env.template"
        if template_file.exists():
            print("Available template:")
            with open(template_file, 'r') as f:
                print(f.read())
        
        response = input("Do you want to continue without proper configuration? (y/N): ")
        if response.lower() != 'y':
            print("Exiting. Please configure .env file first.")
            sys.exit(1)
    
    # Initialize the application
    if initialize_app():
        config = Config()
        print(f"✅ Application initialized successfully!")
        print(f"🎯 Raffle: {config.RAFFLE_NAME}")
        print(f"🌐 Server: http://{config.HOST}:{config.PORT}")
        print(f"📊 Debug mode: {'ON' if config.DEBUG else 'OFF'}")
        print()
        print("🚀 Starting server...")
        
        try:
            app.run(
                host=config.HOST,
                port=config.PORT,
                debug=config.DEBUG
            )
        except KeyboardInterrupt:
            print("\n🛑 Server stopped by user.")
        except Exception as e:
            print(f"❌ Server error: {e}")
            sys.exit(1)
    else:
        print("❌ Application initialization failed.")
        print("Please check your configuration and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()