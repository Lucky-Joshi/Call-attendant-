from flask import Flask, request, Response
from twilio.twiml.voice_response import VoiceResponse, Dial
import json
import os
import logging
from config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
WHITELIST_FILE = Config.WHITELIST_FILE
PERSONAL_SIM_NUMBER = Config.PERSONAL_SIM_NUMBER

def load_whitelist():
    """Load whitelist contacts from JSON file"""
    try:
        if os.path.exists(WHITELIST_FILE):
            with open(WHITELIST_FILE, 'r') as f:
                return json.load(f)
        else:
            # Create default whitelist if file doesn't exist
            default_whitelist = {
                "contacts": [
                    {
                        "name": "Example Contact",
                        "number": "+1234567890",
                        "description": "Example whitelisted contact"
                    }
                ]
            }
            save_whitelist(default_whitelist)
            return default_whitelist
    except Exception as e:
        logger.error(f"Error loading whitelist: {e}")
        return {"contacts": []}

def save_whitelist(whitelist_data):
    """Save whitelist contacts to JSON file"""
    try:
        with open(WHITELIST_FILE, 'w') as f:
            json.dump(whitelist_data, f, indent=2)
        logger.info("Whitelist saved successfully")
    except Exception as e:
        logger.error(f"Error saving whitelist: {e}")

def is_whitelisted(caller_number):
    """Check if the caller number is in the whitelist"""
    whitelist = load_whitelist()
    caller_number = caller_number.strip()
    
    for contact in whitelist.get('contacts', []):
        # Normalize numbers for comparison (remove spaces, dashes, etc.)
        whitelist_number = contact.get('number', '').strip().replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        normalized_caller = caller_number.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        
        if whitelist_number == normalized_caller:
            logger.info(f"Caller {caller_number} is whitelisted as {contact.get('name', 'Unknown')}")
            return True
    
    logger.info(f"Caller {caller_number} is not whitelisted")
    return False

@app.route('/voice', methods=['POST'])
def handle_voice():
    """Handle incoming voice calls from Twilio"""
    try:
        # Get caller information from Twilio
        caller_number = request.form.get('From', '')
        called_number = request.form.get('To', '')
        
        logger.info(f"Incoming call from {caller_number} to {called_number}")
        
        # Create TwiML response
        response = VoiceResponse()
        
        # Check if caller is whitelisted
        if is_whitelisted(caller_number):
            # Forward call to personal SIM
            logger.info(f"Forwarding call from {caller_number} to personal SIM")
            dial = Dial(caller_id=caller_number)
            dial.number(PERSONAL_SIM_NUMBER)
            response.append(dial)
        else:
            # Play auto-response message and hang up
            logger.info(f"Playing auto-response for non-whitelisted caller {caller_number}")
            
            # Use Twilio's text-to-speech
            response.say(
                "Hey! I am ZARA, Lucky's AI assistant. Lucky is busy, kindly drop a message on his WhatsApp. He will get back to you asap.",
                voice='alice',
                language='en-US'
            )
            
            # Hang up the call
            response.hangup()
        
        # Return TwiML response
        return Response(str(response), mimetype='text/xml')
        
    except Exception as e:
        logger.error(f"Error handling voice call: {e}")
        # Return error response
        response = VoiceResponse()
        response.say("Sorry, there was an error processing your call. Please try again later.")
        response.hangup()
        return Response(str(response), mimetype='text/xml')

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "call-attendant"}

@app.route('/whitelist', methods=['GET'])
def get_whitelist():
    """Get current whitelist (for debugging)"""
    whitelist = load_whitelist()
    return whitelist

@app.route('/whitelist', methods=['POST'])
def add_to_whitelist():
    """Add a contact to the whitelist"""
    try:
        data = request.get_json()
        if not data or 'name' not in data or 'number' not in data:
            return {"error": "Name and number are required"}, 400
        
        whitelist = load_whitelist()
        whitelist['contacts'].append({
            "name": data['name'],
            "number": data['number'],
            "description": data.get('description', '')
        })
        save_whitelist(whitelist)
        
        return {"message": "Contact added to whitelist", "contact": data}
    except Exception as e:
        logger.error(f"Error adding to whitelist: {e}")
        return {"error": str(e)}, 500

@app.route('/whitelist/<int:contact_id>', methods=['DELETE'])
def remove_from_whitelist(contact_id):
    """Remove a contact from the whitelist"""
    try:
        whitelist = load_whitelist()
        if 0 <= contact_id < len(whitelist['contacts']):
            removed_contact = whitelist['contacts'].pop(contact_id)
            save_whitelist(whitelist)
            return {"message": "Contact removed from whitelist", "contact": removed_contact}
        else:
            return {"error": "Contact not found"}, 404
    except Exception as e:
        logger.error(f"Error removing from whitelist: {e}")
        return {"error": str(e)}, 500

if __name__ == '__main__':
    # Log configuration
    logger.info(f"Using personal SIM number: {PERSONAL_SIM_NUMBER}")
    if PERSONAL_SIM_NUMBER == '+1234567890':
        logger.warning("Using default personal SIM number. Set PERSONAL_SIM_NUMBER environment variable to configure your actual number")
    
    # Initialize whitelist file
    load_whitelist()
    
    # Run the Flask app
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)
