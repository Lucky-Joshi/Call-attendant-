# Python VoIP Call Auto-Responder with Whitelist

A Python Flask application that automatically handles incoming calls through Twilio, allowing whitelisted contacts to reach your personal SIM while providing an auto-response message to non-whitelisted callers.

## Features

- ✅ **Whitelist Management**: Store and manage allowed contacts in JSON format
- ✅ **Smart Call Routing**: Whitelisted calls are forwarded to your personal SIM
- ✅ **Auto-Response**: Non-whitelisted calls receive an automated message from ZARA
- ✅ **REST API**: Manage whitelist via HTTP endpoints
- ✅ **Production Ready**: Includes logging, error handling, and health checks

## Project Structure

```
call_attendant/
├── app.py              # Main Flask application
├── whitelist.json      # Whitelist contacts storage
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Your Personal SIM Number

Update the `PERSONAL_SIM_NUMBER` variable in `app.py` with your actual personal SIM number:

```python
PERSONAL_SIM_NUMBER = '+1234567890'  # Replace with your actual number
```

Or set it as an environment variable:

```bash
export PERSONAL_SIM_NUMBER="+1234567890"
```

### 3. Configure Twilio

1. **Get Twilio Credentials**:

   - Sign up at [Twilio Console](https://console.twilio.com/)
   - Get your Account SID and Auth Token
   - Purchase a phone number

2. **Set Up Call Forwarding**:

   - Configure your SIM to forward calls to your Twilio number
   - In Twilio Console, set the webhook URL to: `https://your-domain.com/voice`

3. **For Local Testing** (using ngrok):

   ```bash
   # Install ngrok
   npm install -g ngrok

   # Start your Flask app
   python app.py

   # In another terminal, expose your local server
   ngrok http 5000

   # Use the ngrok URL as your Twilio webhook
   # Example: https://abc123.ngrok.io/voice
   ```

### 4. Run the Application

```bash
python app.py
```

The server will start on `http://localhost:5000`

## API Endpoints

### Voice Webhook

- **POST** `/voice` - Twilio webhook for incoming calls
- **GET** `/health` - Health check endpoint

### Whitelist Management

- **GET** `/whitelist` - Get current whitelist
- **POST** `/whitelist` - Add contact to whitelist
- **DELETE** `/whitelist/<contact_id>` - Remove contact from whitelist

### Example: Add Contact to Whitelist

```bash
curl -X POST http://localhost:5000/whitelist \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "number": "+1234567890",
    "description": "Important client"
  }'
```

## How It Works

### Call Flow

1. **Incoming Call**: Someone calls your SIM number
2. **Call Forwarding**: Your SIM forwards the call to your Twilio number
3. **Webhook Trigger**: Twilio sends a POST request to your `/voice` endpoint
4. **Whitelist Check**: The app checks if the caller's number is in the whitelist
5. **Action**:
   - **Whitelisted**: Call is forwarded to your personal SIM
   - **Not Whitelisted**: ZARA plays the auto-response message and hangs up

### TwiML Responses

**For Whitelisted Calls**:

```xml
<Response>
  <Dial callerId="+1234567890">
    <Number>+1234567890</Number>
  </Dial>
</Response>
```

**For Non-Whitelisted Calls**:

```xml
<Response>
  <Say voice="alice" language="en-US">
    Hey! I am ZARA, Lucky's AI assistant. Lucky is busy, kindly drop a message on his WhatsApp. He will get back to you asap.
  </Say>
  <Hangup/>
</Response>
```

## Testing

### 1. Test the Webhook Locally

```bash
# Start the server
python app.py

# Test the webhook with curl
curl -X POST http://localhost:5000/voice \
  -d "From=%2B1234567890&To=%2B1987654321"
```

### 2. Test with Twilio

1. Set up ngrok to expose your local server
2. Configure Twilio webhook to point to your ngrok URL
3. Call your Twilio number from different phones
4. Check the logs to see the call handling

### 3. Test Whitelist Management

```bash
# Get current whitelist
curl http://localhost:5000/whitelist

# Add a contact
curl -X POST http://localhost:5000/whitelist \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Contact", "number": "+1234567890"}'

# Remove a contact (replace 0 with actual contact ID)
curl -X DELETE http://localhost:5000/whitelist/0
```

## Production Deployment

### Using Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Environment Variables

```bash
export PERSONAL_SIM_NUMBER="+1234567890"
export FLASK_ENV="production"
```

### Security Considerations

- Use HTTPS in production
- Validate and sanitize all inputs
- Implement rate limiting
- Use environment variables for sensitive data
- Consider adding authentication for whitelist management endpoints

## Troubleshooting

### Common Issues

1. **Calls not reaching the webhook**:

   - Check Twilio webhook URL configuration
   - Ensure your server is accessible from the internet
   - Verify ngrok is running (for local testing)

2. **Whitelist not working**:

   - Check phone number format (include country code with +)
   - Verify whitelist.json file exists and is valid JSON
   - Check server logs for errors

3. **Personal SIM not receiving calls**:
   - Verify PERSONAL_SIM_NUMBER is correct
   - Check if the number is in E.164 format (+1234567890)
   - Ensure your personal SIM can receive calls

### Logs

The application logs all incoming calls and whitelist checks. Check the console output for debugging information.

## Customization

### Change the Auto-Response Message

Edit the message in the `/voice` endpoint:

```python
response.say(
    "Your custom message here",
    voice='alice',
    language='en-US'
)
```

### Add More Voice Options

Twilio supports different voices and languages. Check the [Twilio documentation](https://www.twilio.com/docs/voice/twiml/say) for available options.

### Modify Whitelist Storage

The current implementation uses JSON files. For production, consider using a database like PostgreSQL or MongoDB.

## License

This project is open source and available under the MIT License.
