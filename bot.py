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
        
        # If user already exists, preserve their joined_date and group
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
        "/inactive [days] - List inactive users (use in group)\n"
        "/sync_members - Sync group members (private DM only)\n"
        "/help - Show this message"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help command"""
    await update.message.reply_text(
        "📋 Inactive User Bot\n\n"
        "Setup (one-time, in private DM):\n"
        "/sync_members <group_name> - Add existing members\n"
        "Then paste member usernames (one per line or comma-separated)\n\n"
        "Usage (in group):\n"
        "/inactive - Show inactive for 60 days\n"
        "/inactive 30 - Show inactive for 30 days\n"
        "/inactive 7 - Show inactive for 7 days\n\n"
        "Examples:\n"
        "/sync_members @my_group (in private DM)\n"
        "/inactive (in the group)\n"
        "/inactive 14 (in the group)"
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
    """Start private sync process - only works in DM"""
    
    # Check if this is a DM
    if update.message.chat.type != 'private':
        await update.message.reply_text(
            "🔒 For privacy, send /sync_members to me in a private DM.\n\n"
            f"Click: https://t.me/{(await context.bot.get_me()).username}"
        )
        return
    
    # Check if group name provided
    if not context.args:
        await update.message.reply_text(
            "📋 Usage: /sync_members <group_name>\n\n"
            "Examples:\n"
            "/sync_members @my_group\n"
            "/sync_members my_group\n\n"
            "After sending the command, paste member usernames:\n"
            "• One per line\n"
            "• Or comma-separated\n"
            "• With or without @ symbol\n\n"
            "Example input:\n"
            "john_doe\n"
            "jane_smith\n"
            "@alex_user"
        )
        return
    
    group_name = context.args[0].strip('@').lower()
    context.user_data['syncing_members'] = True
    context.user_data['sync_group_name'] = group_name
    
    await update.message.reply_text(
        f"📋 Ready to sync members for: {group_name}\n\n"
        "Paste member usernames (one per line or comma-separated):\n\n"
        "Type 'cancel' to stop."
    )

async def process_member_sync(members_text: str, update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Process and save member list"""
    
    group_name = context.user_data.get('sync_group_name', 'default')
    user_data = load_user_data()
    
    # Parse members from input (split by newline or comma)
    members = [m.strip() for m in members_text.replace(',', '\n').split('\n') if m.strip()]
    
    if not members:
        await update.message.reply_text("❌ No members found. Please provide member usernames.")
        return
    
    joined_date = datetime.now().isoformat()
    added_count = 0
    skipped_count = 0
    invalid_count = 0
    
    for member in members:
        # Clean up member name
        member = member.strip('@').strip()
        if not member:
            continue
        
        # Create unique ID for synced members using username hash
        # Use a large number to avoid collision with real user IDs
        user_id = f"synced_{group_name}_{hash(member) % (10**8)}"
        
        if user_id not in user_data:
            user_data[user_id] = {
                'username': member,
                'group': group_name,
                'joined_date': joined_date,
                'last_post': None  # They haven't posted yet
            }
            added_count += 1
        else:
            skipped_count += 1
    
    save_user_data(user_data)
    context.user_data['syncing_members'] = False
    
    message = f"✅ Sync complete for: {group_name}\n\n"
    message += f"Added: {added_count} members\n"
    if skipped_count > 0:
        message += f"Skipped: {skipped_count} (already tracked)\n"
    message += f"\nGoing forward:\n"
    message += f"• New members who join will be automatically tracked\n"
    message += f"• Member posts will be recorded\n"
    message += f"• Use /inactive 30 in the group to see inactive users"
    
    await update.message.reply_text(message)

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

async def get_group_identifier(update: Update, context: ContextTypes.DEFAULT_TYPE) -> str:
    """Get unique identifier for the group where command was run"""
    if update.message and update.message.chat:
        return str(update.message.chat.id)
    return None

async def inactive_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List users who haven't posted in X days"""
    
    # Must be run in a group
    if update.message.chat.type not in ['group', 'supergroup']:
        await update.message.reply_text(
            "❌ This command must be run in a group.\n\n"
            "First, run /sync_members <group_name> in a private DM to add members."
        )
        return
    
    # Check if user is admin
    if not await is_group_admin(update, context):
        await update.message.reply_text("❌ Only group admins can use this command.")
        return
    
    # Get group identifier
    group_id = await get_group_identifier(update, context)
    
    # Get days from command or default to 60
    days = 60
    if context.args:
        try:
            days = int(context.args[0])
            if days < 1:
                await update.message.reply_text("❌ Days must be at least 1.")
                return
        except ValueError:
            await update.message.reply_text("❌ Please provide a valid number of days.\nUsage: /inactive 30")
            return
    
    user_data = load_user_data()
    group_name = update.message.chat.title or "this group"
    
    # Find all members tracked for this group (by group_id from new members, or by synced group name)
    group_members = {}
    
    # First, add members synced via /sync_members (they have 'group' field with group name)
    # We need to match by group name - get it from the synced members or track it separately
    
    # For now, include all users and filter by group context
    for uid, data in user_data.items():
        # Include synced members from matching group name
        if uid.startswith('synced_') and group_name.lower() in uid.lower():
            group_members[uid] = data
        # Include non-synced members (they post in the group they belong to)
        elif not uid.startswith('synced_'):
            group_members[uid] = data
    
    if not group_members:
        await update.message.reply_text(
            f"📊 No members tracked for this group yet.\n\n"
            "Run /sync_members <group_name> in a private DM first to add existing members."
        )
        return
    
    cutoff_date = datetime.now() - timedelta(days=days)
    inactive_list = []
    never_posted_list = []
    
    for user_id, data in group_members.items():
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
            f"✅ No inactive users!\n\n"
            f"All tracked members have posted within {days} days."
        )
        return
    
    # Sort by most inactive first
    all_inactive.sort(key=lambda x: x['days'], reverse=True)
    
    # Format message
    message = f"⏰ Inactive users ({days}+ days):\n\n"
    
    for i, user in enumerate(all_inactive, 1):
        if user['status'] == 'never_posted':
            message += f"{i}. @{user['username']} - Never posted (joined {user['days']} days ago)\n"
        else:
            message += f"{i}. @{user['username']} - {user['days']} days inactive\n"
    
    message += f"\n📊 Total: {len(all_inactive)} inactive users"
    message += f"\n  • {len(inactive_list)} inactive"
    message += f"\n  • {len(never_posted_list)} never posted"
    
    await update.message.reply_text(message)

async def handle_private_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle messages in private chat"""
    
    # Check if we're waiting for member list
    if context.user_data.get('syncing_members') and update.message.text:
        text = update.message.text.strip()
        
        if text.lower() == 'cancel':
            context.user_data['syncing_members'] = False
            await update.message.reply_text("❌ Sync cancelled.")
            return
        
        await process_member_sync(text, update, context)
        return
    
    # Otherwise just track the message
    track_message(update)

async def handle_group_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle messages in group"""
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
    
    # Message handlers - separate for private and group
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE,
        handle_private_message
    ))
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND & filters.ChatType.GROUPS,
        handle_group_message
    ))
    
    # Track new members joining
    application.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, handle_new_member))
    
    # Error handler
    application.add_error_handler(error_handler)
    
    logger.info("Bot started polling...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
