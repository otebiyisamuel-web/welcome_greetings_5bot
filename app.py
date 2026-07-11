import os
import logging
import json
from flask import Flask, request, jsonify
import requests

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Get bot token from environment variables
BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
if not BOT_TOKEN:
    logger.error("TELEGRAM_BOT_TOKEN not set in environment variables")
    exit(1)

# Telegram API URL
TELEGRAM_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

def send_message(chat_id, text, parse_mode='HTML'):
    """Send a message to a Telegram chat"""
    url = f"{TELEGRAM_URL}/sendMessage"
    payload = {
        'chat_id': chat_id,
        'text': text,
        'parse_mode': parse_mode
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        logger.error(f"Error sending message: {e}")
        return None

def get_welcome_message(first_name=None, username=None):
    """Generate a personalized welcome message"""
    name = first_name or username or 'there'
    return f"""
🎉 <b>Welcome to the Community, {name}!</b> 🎉

Thank you for joining! I'm your friendly greeting bot.

✨ <b>What I can do:</b>
• Send personalized welcome messages
• Reply to your messages
• Help you get started

<b>Commands:</b>
/start - See this welcome message again
/help - Get help information
/about - Learn about this bot

🔗 <b>Links:</b>
• GitHub: [Project Repository](https://github.com/yourusername/welcome-bot)
• Support: [Contact Admin](https://t.me/yourusername)

Have a great day! 🌟
"""

def get_help_message():
    return """
<b>🤖 Help Center</b>

<b>Available Commands:</b>
/start - Welcome message
/help - Show this help
/about - About this bot

<b>How to use:</b>
Just send me any message and I'll reply!
I'm here to greet new members and assist.

<b>Need support?</b>
Contact the bot admin for assistance.
"""

def get_about_message():
    return """
<b>ℹ️ About This Bot</b>

<b>Name:</b> Welcome Greetings Bot
<b>Version:</b> 1.0.0
<b>Developer:</b> Your Name

<b>Features:</b>
• Automatic welcome messages
• Smart reply system
• User-friendly interface

<b>Tech Stack:</b>
• Python 3.9+
• Flask (Web Framework)
• Telegram Bot API
• Railway (Hosting)
• GitHub (Version Control)

Made with ❤️ for the community
"""

def handle_message(update):
    """Process incoming messages"""
    try:
        # Extract message details
        message = update.get('message', {})
        chat_id = message.get('chat', {}).get('id')
        text = message.get('text', '').strip()
        user = message.get('from', {})
        first_name = user.get('first_name', '')
        username = user.get('username', '')

        if not chat_id:
            return

        logger.info(f"Message from {first_name} ({username}): {text}")

        # Handle commands
        if text.startswith('/'):
            if text == '/start':
                response = get_welcome_message(first_name, username)
            elif text == '/help':
                response = get_help_message()
            elif text == '/about':
                response = get_about_message()
            else:
                response = "🤔 Unknown command. Try /help to see available commands."
            
            send_message(chat_id, response)
            return

        # Handle regular messages (auto-reply)
        if text:
            reply = f"""
👋 <b>Hello {first_name or 'there'}!</b>

I received your message: 
<blockquote>{text[:200]}</blockquote>

💡 Try using /help to see what I can do!
"""
            send_message(chat_id, reply)
            
    except Exception as e:
        logger.error(f"Error handling message: {e}")

@app.route('/', methods=['GET'])
def home():
    """Health check endpoint for Railway"""
    return jsonify({
        'status': 'online',
        'bot': 'Welcome Greetings Bot',
        'version': '1.0.0'
    })

@app.route('/webhook', methods=['POST'])
def webhook():
    """Handle incoming webhook updates from Telegram"""
    try:
        # Get the update from Telegram
        update = request.get_json()
        if not update:
            return jsonify({'status': 'error', 'message': 'No data received'}), 400

        logger.info(f"Received update: {update}")
        
        # Process the update
        handle_message(update)
        
        return jsonify({'status': 'ok'}), 200
        
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/setwebhook', methods=['GET'])
def set_webhook():
    """Set the webhook URL for the bot"""
    try:
        # Get the public URL from Railway
        # Railway automatically provides this as PUBLIC_URL or you can use the domain
        public_url = os.environ.get('RAILWAY_STATIC_URL', os.environ.get('PUBLIC_URL'))
        
        if not public_url:
            return jsonify({
                'status': 'error',
                'message': 'RAILWAY_STATIC_URL or PUBLIC_URL not set'
            }), 400
        
        # Remove trailing slash if present
        webhook_url = f"{public_url.rstrip('/')}/webhook"
        
        # Set webhook via Telegram API
        url = f"{TELEGRAM_URL}/setWebhook"
        payload = {'url': webhook_url}
        
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        
        return jsonify({
            'status': 'success',
            'message': 'Webhook set successfully',
            'webhook_url': webhook_url,
            'telegram_response': response.json()
        })
        
    except Exception as e:
        logger.error(f"Error setting webhook: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    logger.info(f"Starting bot on port {port}")
    app.run(host='0.0.0.0', port=port, debug=False)
