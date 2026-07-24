# Telegram Inactive User Bot

A bot that tracks user activity in your Telegram group and lists users who haven't posted in a specified number of days.

## Features

- 📊 Tracks when users post in the group
- ⏰ Lists inactive users (default: 60+ days)
- 🔒 Group admins only - automatically detects group admins
- 💾 Stores data in a simple JSON file
- ✨ No configuration needed - just add to group!

## Setup Instructions

### 1. Create a Telegram Bot

1. Open Telegram and search for **@BotFather**
2. Send `/start` and then `/newbot`
3. Follow the prompts to create your bot
4. Copy the **API Token** (you'll need this)

### 2. Deploy to Replit (Easy for beginners)

1. Go to https://replit.com
2. Sign up or log in with GitHub
3. Click **Create** → **Import from GitHub**
4. Paste: `https://github.com/peterJnumber1/telegram-inactive-user-bot`
5. Click **Import**

### 3. Configure the Bot

1. In Replit, find the `.env.example` file
2. Edit it and paste your bot token:
   ```
   TELEGRAM_BOT_TOKEN=your_token_from_botfather
   ```
3. Rename the file from `.env.example` to `.env`
4. Click **Run** at the top

### 4. Add Bot to Your Group

1. Open Telegram
2. Go to your group
3. Tap the group name → **Add Members**
4. Search for your bot and add it
5. Make the bot an **admin** in the group (important!)
6. Done! ✅

## Usage

In your Telegram group, any **group admin** can run:

- `/start` - Show welcome message
- `/help` - Show help
- `/inactive` - List users inactive for 60+ days
- `/inactive <days>` - List users inactive for X+ days

### Examples

```
/inactive 60     → Shows users who haven't posted in 60+ days
/inactive 30     → Shows users who haven't posted in 30+ days
/inactive 7      → Shows users who haven't posted in 7+ days
```

## How It Works

1. Bot automatically tracks every message posted in the group
2. Stores username and last post timestamp
3. When a group admin runs `/inactive`, it shows who hasn't posted recently
4. Only group admins can use the command (no special setup needed!)

## Deployment Options

### Option 1: Replit (Recommended for beginners)
- Free tier available
- Bot runs 24/7 automatically
- Easy to manage

### Option 2: Your Computer
Just run: `python bot.py`
(Keep the terminal running)

### Option 3: Other Hosting
- Railway, Heroku, Cloud Run, DigitalOcean, etc.

## Data Storage

User activity is stored in `user_activity.json`. Example:

```json
{
  "123456789": {
    "username": "john_doe",
    "last_post": "2026-07-24T15:30:45.123456"
  }
}
```

## Troubleshooting

**Bot not responding:**
- Check that TOKEN is correct in `.env`
- Make sure bot is added to the group as admin
- Restart the bot (click Stop, then Run in Replit)

**Command not working:**
- Only group admins can use `/inactive`
- Make sure bot has message permissions in group
- Bot must be an admin in the group to check other admins

**No users showing as inactive:**
- Bot needs to track messages first
- Wait for users to post, then check inactive list

## License

MIT