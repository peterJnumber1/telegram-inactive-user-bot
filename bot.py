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
        
        # If user already exists, preserve their joined_date
        if user_id not in user_data:
            user_data[user_id] = {
                'username': username,
                'joined_date': datetime.now().isoformat(),
                'last_post': datetime.now().isoformat()
            }
        else:
            # Update last_post but keep joined_date
            user_data[user_id]['last_post'] = datetime.now().isoformat()
            user_data[user_id]['username'] = username  # Update username in case it changed
        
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
        "/inactive <days> - List users inactive for X days\n"
        "/sync_members - Sync current group members (admin only)\n\n"
        "Only group admins can use /inactive and /sync_members"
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

async def sync_members(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start sync_members process - admin only"""
    
    # Check if user is a group admin
    if not await is_group_admin(update, context):
        await update.message.reply_text("❌ Only group admins can use this command.")
        return
    
    # Set state to expect member list
    context.user_data['syncing_members'] = True
    context.user_data['sync_chat_id'] = update.message.chat.id
    
    await update.message.reply_text(
        "📋 Member Sync Instructions:\n\n"
        "1. Go to your group info\n"
        "2. Copy all member names/usernames\n"
        "3. Send them here (one per line or comma-separated)\n\n"
        "Example format:\n"
        "john_doe\n"
        "jane_smith\n"
        "@username\n\n"
        "Type 'cancel' to stop."
    )

async def handle_sync_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle member list input for sync"""
    
    if not context.user_data.get('syncing_members'):
        return
    
    text = update.message.text.strip()
    
    if text.lower() == 'cancel':
        context.user_data['syncing_members'] = False
        await update.message.reply_text("❌ Sync cancelled.")
        return
    
    user_data = load_user_data()
    
    # Parse members from input (split by newline or comma)
    members = [m.strip() for m in text.replace(',', '\n').split('\n') if m.strip()]
    
    if not members:
        await update.message.reply_text("❌ No members found. Please paste member names.")
        return
    
    joined_date = datetime.now().isoformat()
    added_count = 0
    
    for member in members:
        # Clean up member name
        member = member.strip('@').strip()
        if not member:
            continue
        
        # Use member name as both ID and username for synced members
        # Use a hash to create consistent IDs for synced members
        user_id = f"synced_{hash(member) % 10**8}"
        
        if user_id not in user_data:
            user_data[user_id] = {
                'username': member,
                'joined_date': joined_date,
                'last_post': None  # They haven't posted yet
            }
            added_count += 1
    
    save_user_data(user_data)
    context.user_data['syncing_members'] = False
    
    await update.message.reply_text(
        f"✅ Sync complete!\n\n"
        f"Added {added_count} members.\n"
        f"Going forward, new members will be automatically tracked when they join.\n\n"
        f"Try /inactive 30 to see inactive members!"
    )

async def handle_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Track when new members join the group"""
    if update.message and update.message.new_chat_members:
        user_data = load_user_data()
        for user in update.message.new_chat_members:
            user_id = str(user.id)
            username = user.username or user.first_name
            
            # Only add if not already tracked
            if user_id not in user_data:
                user_data[user_id] = {
                    'username': username,
                    'joined_date': datetime.now().isoformat(),
                    'last_post': None  # They haven't posted yet
                }
                logger.info(f"New member tracked: {username} ({user_id})")
        
        save_user_data(user_data)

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
    
    user_data = load_user_data()
    
    if not user_data:
        await update.message.reply_text("📊 No user data recorded yet. Run /sync_members first!")
        return
    
    cutoff_date = datetime.now() - timedelta(days=days)
    inactive_list = []
    never_posted_list = []
    
    for user_id, data in user_data.items():
        try:
            username = data.get('username', 'Unknown')
            last_post = data.get('last_post')
            
            # User who never posted
            if last_post is None:
                joined_date = datetime.fromisoformat(data.get('joined_date', datetime.now().isoformat()))
                days_since_join = (datetime.now() - joined_date).days
                never_posted_list.append({
                    'username': username,
                    'days': days_since_join,
                    'status': 'never_posted'
                })
            else:
                # User who posted but might be inactive
                last_post_dt = datetime.fromisoformat(last_post)
                if last_post_dt < cutoff_date:
                    days_inactive = (datetime.now() - last_post_dt).days
                    inactive_list.append({
                        'username': username,
                        'days': days_inactive,
                        'status': 'inactive'
                    })
        except Exception as e:
            logger.error(f"Error processing user {user_id}: {e}")
            pass
    
    # Combine lists
    all_inactive = inactive_list + never_posted_list
    
    if not all_inactive:
        await update.message.reply_text(
            f"✅ No inactive users found!\n\n"
            f"All tracked members have posted within {days} days."
        )
        return
    
    # Sort by most inactive first
    all_inactive.sort(key=lambda x: x['days'], reverse=True)
    
    # Format message
    message = f"⏰ Users inactive for {days}+ days:\n\n"
    
    for i, user in enumerate(all_inactive, 1):
        if user['status'] == 'never_posted':
            message += f"{i}. @{user['username']} - Never posted (joined {user['days']} days ago)\n"
        else:
            message += f"{i}. @{user['username']} - {user['days']} days inactive\n"
    
    message += f"\n📊 Total: {len(all_inactive)} inactive users"
    message += f"\n  • {len(inactive_list)} users inactive"
    message += f"\n  • {len(never_posted_list)} users never posted"
    
    await update.message.reply_text(message)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all messages"""
    # Handle member sync input
    if context.user_data.get('syncing_members'):
        await handle_sync_input(update, context)
        return
    
    # Track message activity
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
    application.add_handler(CommandHandler("sync_members", sync_members))
    
    # Message handlers - sync input takes priority
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Track new members joining
    application.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, handle_new_member))
    
    # Error handler
    application.add_error_handler(error_handler)
    
    logger.info("Bot started polling...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
