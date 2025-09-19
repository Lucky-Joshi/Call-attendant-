import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the Call Attendant application"""
    
    # Personal SIM number - the number that should receive whitelisted calls
    PERSONAL_SIM_NUMBER = os.getenv('PERSONAL_SIM_NUMBER', '+1234567890')
    
    # Flask configuration
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Twilio configuration
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
    
    # Application settings
    WHITELIST_FILE = 'whitelist.json'
    HOST = '0.0.0.0'
    PORT = int(os.getenv('PORT', 5000))
