import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # Email Configuration
    RESEND_API_KEY = os.getenv('RESEND_API_KEY')
    FROM_EMAIL = os.getenv('FROM_EMAIL')
    FROM_NAME = os.getenv('FROM_NAME', 'Flexprice')
    
    # Google Sheets Configuration
    GOOGLE_SHEETS_CREDENTIALS_JSON = os.getenv('GOOGLE_SHEETS_CREDENTIALS_JSON')
    GOOGLE_SHEET_ID = os.getenv('GOOGLE_SHEET_ID')
    
    # Raffle Configuration
    RAFFLE_NAME = os.getenv('RAFFLE_NAME', 'Awesome Raffle')
    RAFFLE_DESCRIPTION = os.getenv('RAFFLE_DESCRIPTION', 'Enter for a chance to win!')
    WINNER_SELECTION_INTERVAL = int(os.getenv('WINNER_SELECTION_INTERVAL', 3600))
    NOTIFICATION_MINUTES_BEFORE = int(os.getenv('NOTIFICATION_MINUTES_BEFORE', 10))
    
    # Flask Configuration
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
    HOST = os.getenv('FLASK_HOST', '0.0.0.0')
    PORT = int(os.getenv('FLASK_PORT', 5000))
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Form Configuration
    GOOGLE_FORM_URL = os.getenv('GOOGLE_FORM_URL')
    
    # File Paths
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    LOGS_DIR = os.path.join(BASE_DIR, 'logs')
    EXPORTS_DIR = os.path.join(BASE_DIR, 'exports')
    TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
    STATIC_DIR = os.path.join(BASE_DIR, 'static')
    
    # Email Templates
    TICKET_EMAIL_SUBJECT = f"Your {RAFFLE_NAME} Entry Confirmation"
    WINNER_NOTIFICATION_SUBJECT = f"{RAFFLE_NAME} - Winner Selection Alert!"
    WINNER_ANNOUNCEMENT_SUBJECT = f"🎉 Congratulations! You won {RAFFLE_NAME}!"
    
    @staticmethod
    def validate_config():
        """Validate that required configuration is present"""
        required_vars = [
            'RESEND_API_KEY',
            'FROM_EMAIL',
            'GOOGLE_SHEETS_CREDENTIALS_JSON',
            'GOOGLE_SHEET_ID',
            'GOOGLE_FORM_URL'
        ]
        
        missing_vars = []
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return True