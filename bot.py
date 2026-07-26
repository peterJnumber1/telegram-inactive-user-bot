import os
import json
import logging
from datetime import datetime, timedelta
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Load environment variables
load_dotenv()
TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Database file
DB_FILE = 'user_activity.json'

def load_user_data():
    """Load user activity data from file"""
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_user_data(data):
    """Save user activity data to file"""
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def track_message(update: Update):
    """Track when a user posts a message"""
    if update.message and update.message.from_user:
        user_data = load_user_data()
        user_id = str(update.message.from_user.id)
        username = update.message.from_user.username or update.message.from_user.first_name
        
        user_data[user_id] = {
            'username': username,
            'last_post': datetime.now().isoformat()
        }
        
        save_user_data(user_data)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command"""
    await update.message.reply_text(
        "👋 Hi! I'm an inactive user tracker bot.\n\n"
        "Commands:\n"
        "/inactive - List users who haven't posted in 60 days\n"
        "/help - Show this message"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help command"""
    await update.message.reply_text(
        "📋 Inactive User Bot\n\n"
        "Commands:\n"
        "/inactive - List users who haven't posted in 60 days\n"
        "/inactive <days> - List users inactive for X days\n\n"
        "Only group admins can use /inactive command"
    )

async def is_group_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Check if user is a group admin"""
    if not update.message or not update.message.chat:
        return False
    
    # Check if it's a group
    if update.message.chat.type not in ['group', 'supergroup']:
        return False
    
    # Get bot instance to check admin status
    user_id = update.message.from_user.id
    chat_id = update.message.chat.id
    
    try:
        chat_admins = await context.bot.get_chat_administrators(chat_id)
        admin_ids = [admin.user.id for admin in chat_admins]
        return user_id in admin_ids
    except:
        return False

async def inactive_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List users who haven't posted in X days"""
    
    # Check if user is a group admin
    if not await is_group_admin(update, context):
        await update.message.reply_text("❌ Only group admins can use this command.")
        return
    
    # Get days from command or default to 60
    days = 60
    if context.args:
        try:
            days = int(context.args[0])
        except ValueError:
            await update.message.reply_text("❌ Please provide a valid number of days.\nUsage: /inactive 60")
            return
    
    chat_id = update.message.chat.id
    user_data = load_user_data()
    
    # Get all group members
    try:
        chat_members = await context.bot.get_chat_member_count(chat_id)
        # Note: get_chat_member_count only gives count, we need to get actual members differently
        # We'll use a workaround: track members from posted messages + identify non-posters
        
        # Get all members who have posted
        posted_user_ids = set(user_data.keys())
        
        cutoff_date = datetime.now() - timedelta(days=days)
        inactive_list = []
        
        # Users who posted but are inactive
        for user_id, data in user_data.items():
            try:
                last_post = datetime.fromisoformat(data['last_post'])
                if last_post < cutoff_date:
                    days_inactive = (datetime.now() - last_post).days
                    inactive_list.append({
                        'username': data['username'],
                        'days': days_inactive,
                        'status': 'inactive'
                    })
            except:
                pass
        
        if not inactive_list:
            await update.message.reply_text(
                f"✅ No inactive users found (all active users posted within {days} days)\n\n"
                f"💡 Note: This bot only tracks users after they post their first message. "
                f"Users who never posted won't appear here."
            )
            return
        
        # Sort by most inactive first
        inactive_list.sort(key=lambda x: x['days'], reverse=True)
        
        # Format message
        message = f"⏰ Users inactive for {days}+ days:\n\n"
        for i, user in enumerate(inactive_list, 1):
            message += f"{i}. @{user['username']} - {user['days']} days\n"
        
        message += f"\n📊 Total: {len(inactive_list)} inactive users"
        message += f"\n\n💡 Note: Bot only tracks users after they post their first message."
        
        await update.message.reply_text(message)
        
    except Exception as e:
        logger.error(f"Error in inactive_users: {e}")
        await update.message.reply_text(f"❌ Error fetching group members: {str(e)}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all messages to track user activity"""
    track_message(update)

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log errors"""
    logger.warning(f'Update "{update}" caused error "{context.error}"')

def main():
    """Start the bot"""
    if not TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN not found in .env file")
    
    application = Application.builder().token(TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("inactive", inactive_users))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Error handler
    application.add_error_handler(error_handler)
    
    logger.info("Bot started polling...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
