# Telegram Inactive User Bot

A bot that tracks user activity in your Telegram group and lists users who haven't posted in a specified number of days.

## Features

- 📊 Tracks when users post in the group
- ⏰ Lists inactive users (default: 60+ days)
- 🔒 Admin-only commands
- 💾 Stores data in a simple JSON file

## Setup Instructions

### 1. Create a Telegram Bot

1. Open Telegram and search for **@BotFather**
2. Send `/start` and then `/newbot`
3. Follow the prompts to create your bot
4. Copy the **API Token** (you'll need this)

### 2. Get Your User ID

1. Search for **@userinfobot** on Telegram
2. Send `/start`
3. It will show your **User ID** (you'll need this as ADMIN_ID)

### 3. Clone and Setup the Repository

```bash
git clone https://github.com/peterJnumber1/telegram-inactive-user-bot.git
cd telegram-inactive-user-bot
```

### 4. Create `.env` File

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Edit `.env` with:
```
TELEGRAM_BOT_TOKEN=your_token_from_botfather
ADMIN_ID=your_user_id_from_userinfobot
GROUP_ID=-your_group_id (see note below)
```

**Note:** To get `GROUP_ID`:
1. Add the bot to your group
2. Send any message in the group
3. Run the bot once and check the logs, or send `/chatid` in the group

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Bot

```bash
python bot.py
```

## Usage

### Commands

- `/start` - Show welcome message
- `/help` - Show help
- `/inactive` - List users inactive for 60+ days
- `/inactive <days>` - List users inactive for X+ days (example: `/inactive 30`)

### Example

```
/inactive 60     → Shows users who haven't posted in 60+ days
/inactive 7      → Shows users who haven't posted in 7+ days
```

## How It Works

1. Bot tracks every message posted in the group
2. Stores username and last post timestamp
3. When you run `/inactive`, it compares timestamps with current time
4. Shows a list of inactive users

## Deployment Options

### Option 1: Run on Your Computer (Simple)
Just keep the terminal running with `python bot.py`

### Option 2: Deploy to Free Hosting
- **Replit** (free tier) - Easy for beginners
- **Heroku** (limited free tier) - More robust
- **Railway** - Modern alternative to Heroku
- **Cloud Run (Google)** - Serverless option

### Option 3: VPS
- DigitalOcean, Linode, AWS - Full control but costs money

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
- Check logs for errors

**Command not working:**
- Only admins can use `/inactive` (check ADMIN_ID)
- Make sure bot has message permissions in group

**No users showing as inactive:**
- Bot needs to track messages first
- Wait for users to post, then check inactive list

## License

MIT
