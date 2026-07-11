import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Get bot token from environment
BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
if not BOT_TOKEN:
    logger.error("TELEGRAM_BOT_TOKEN not set in environment variables")
    exit(1)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send welcome message when /start is issued"""
    user = update.effective_user
    first_name = user.first_name or 'there'
    username = user.username or ''
    
    welcome_text = f"""
🎉 <b>Welcome to the Community, {first_name}!</b> 🎉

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
    
    keyboard = [
        [InlineKeyboardButton("📖 Help", callback_data='help'),
         InlineKeyboardButton("ℹ️ About", callback_data='about')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(welcome_text, parse_mode='HTML', reply_markup=reply_markup)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send help message"""
    help_text = """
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
    await update.message.reply_text(help_text, parse_mode='HTML')

async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send about message"""
    about_text = """
<b>ℹ️ About This Bot</b>

<b>Name:</b> Welcome Greetings Bot
<b>Version:</b> 1.0.0
<b>Developer:</b> Your Name

<b>Features:</b>
• Automatic welcome messages
• Smart reply system
• User-friendly interface
• Inline buttons

<b>Tech Stack:</b>
• Python 3.9+
• python-telegram-bot
• Railway (Hosting)
• GitHub (Version Control)

Made with ❤️ for the community
"""
    await update.message.reply_text(about_text, parse_mode='HTML')

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Echo the user message with a friendly response"""
    user = update.effective_user
    first_name = user.first_name or 'there'
    text = update.message.text
    
    reply_text = f"""
👋 <b>Hello {first_name}!</b>

I received your message: 
<blockquote>{text[:200]}</blockquote>

💡 Try using /help to see what I can do!
"""
    await update.message.reply_text(reply_text, parse_mode='HTML')

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle inline button callbacks"""
    query = update.callback_query
    await query.answer()
    
    if query.data == 'help':
        await help_command(update, context)
    elif query.data == 'about':
        await about_command(update, context)

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log errors"""
    logger.error(f"Update {update} caused error {context.error}")

def main():
    """Start the bot"""
    logger.info("Starting bot...")
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("about", about_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Add error handler
    application.add_error_handler(error_handler)
    
    # Start polling
    logger.info("Bot started polling...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
