# Telegram Inactive User Tracker Bot

A Telegram bot that tracks inactive members in your groups and generates reports on who hasn't been posting.

## Features

✅ **Private member syncing** - Paste existing members in private DM (stays hidden from group)  
✅ **Automatic tracking** - Bot auto-tracks new members who join  
✅ **Activity monitoring** - Records when members post messages  
✅ **Flexible reporting** - Check inactive users for any number of days  
✅ **User ID tracking** - Reliable tracking even if usernames change  
✅ **Readable reports** - Shows usernames so admins know who's inactive  

## Quick Start

### 1. Create a Telegram Bot

1. Open Telegram and search for **@BotFather**
2. Send `/newbot`
3. Follow the prompts to create your bot
4. Copy the **bot token** (looks like `123456789:ABCdefGHIjklmNOpqrsTUVwxyz`)

### 2. Set Up on Replit (Recommended)

1. Go to https://replit.com
2. Click **Create** → **Import from GitHub**
3. Paste: `https://github.com/peterJnumber1/telegram-inactive-user-bot`
4. Click **Import**

### 3. Add Your Bot Token

1. In Replit, create a new file called `.env`
2. Add this line:
   ```
   TELEGRAM_BOT_TOKEN=your_bot_token_here
   ```
3. Replace `your_bot_token_here` with your actual token from BotFather

### 4. Install Dependencies

**Option A: Use Replit's Package Manager (Easiest)**
1. Click the **Packages** icon (left sidebar)
2. Search for `python-telegram-bot` → Click **Add**
3. Search for `python-dotenv` → Click **Add**

**Option B: Create requirements.txt**
1. Create a file called `requirements.txt`
2. Add these lines:
   ```
   python-telegram-bot
   python-dotenv
   ```
3. In the Replit terminal, run: `pip install -r requirements.txt`

### 5. Start the Bot

1. Click the **Run** button at the top
2. You should see "Bot started polling..." in the console
3. Done! The bot is now live

## Usage

### One-Time Setup (In Private DM with Bot)

1. **Open a private chat with your bot**
2. **Send this command** (replace `my_group` with your group name):
   ```
   /sync_members my_group
   ```
3. **Paste your existing members** (one per line or comma-separated):
   ```
   john_doe
   jane_smith
   @alex_user
   mike_johnson
   ```
4. **Done!** Bot confirms sync is complete. Now go to your group.

### Check Inactive Users (In Your Group)

Only **group admins** can use this command. Add the bot to your group first and make it an admin.

```
/inactive              → Shows users inactive for 60+ days
/inactive 30           → Shows users inactive for 30+ days
/inactive 7            → Shows users inactive for 7+ days
/inactive 100          → Shows users inactive for 100+ days
```

### Example Report

```
⏰ Inactive users (30+ days):

1. @john_doe - 45 days inactive
2. @jane_smith - Never posted (joined 20 days ago)
3. @alex_user - 32 days inactive

📊 Total: 3 inactive users
  • 2 inactive
  • 1 never posted
```

## How It Works

**Step 1: Sync existing members (private, hidden from group)**
- You run `/sync_members <group_name>` in a private DM with the bot
- You paste the usernames of existing members
- No one in the group sees this exchange

**Step 2: Bot tracks automatically**
- New members who join → automatically recorded
- Members who post → last post time recorded
- Bot runs silently in the background

**Step 3: Get reports**
- Run `/inactive 30` in the group (admin only)
- Bot shows who's inactive and who's never posted

## Adding Bot to Your Group

1. In Telegram, go to your group
2. Tap the group name → **Add Members**
3. Search for your bot username
4. Add it to the group
5. Go to **Group Info** → **Administrators** → Add your bot as admin
6. That's it! Now you can use `/inactive`

## Data Storage

- Member data is stored in `user_activity.json` (a local file)
- Each member's record includes:
  - Username (updated when they post)
  - Join date
  - Last post timestamp
- Data stays on your Replit or your computer - no cloud storage

## Commands Reference

| Command | Where | Who | Purpose |
|---------|-------|-----|---------|
| `/sync_members <name>` | Private DM | Anyone | Add existing members to track |
| `/inactive [days]` | Group | Admins only | Show inactive users |
| `/help` | Group or DM | Anyone | Show available commands |
| `/start` | Group or DM | Anyone | Welcome message |

## Troubleshooting

### Bot not responding?
- ✅ Check `.env` has the correct `TELEGRAM_BOT_TOKEN`
- ✅ Make sure the bot is running (see "Bot started polling..." in console)
- ✅ Add the bot to your group
- ✅ Make the bot an **admin** in the group

### `/sync_members` not working?
- ⚠️ This command **only works in private DM**, not in groups
- ⚠️ Open a private chat with your bot
- ⚠️ Use format: `/sync_members <group_name>` then paste members

### `/inactive` not working?
- ⚠️ This command **only works in groups**, not in DMs
- ⚠️ Only **group admins** can use it
- ✅ Make sure you synced members first with `/sync_members`

### Usernames showing as "Unknown"?
- If a synced member never posts, their username may not update
- Next time they post, their current username will be recorded

### No data showing?
- Run `/sync_members` first to add existing members
- Wait for members to post a message (bot tracks new posts)
- Then run `/inactive 7` to see recent activity

## Deployment Options

**Replit (Recommended)**
- Free tier available
- Bot runs continuously
- Easy to manage and update

**Local Computer**
```bash
pip install python-telegram-bot python-dotenv
python bot.py
```

**Other Hosting**
- Railway
- Heroku
- Cloud Run
- DigitalOcean
- Any service that can run Python

## File Structure

```
telegram-inactive-user-bot/
├── bot.py                 # Main bot code
├── README.md             # This file
├── .env                  # Your bot token (create this)
├── requirements.txt      # Python dependencies (optional)
└── user_activity.json    # Member data (auto-created)
```

## Security Notes

- **Keep your `.env` file private** - never share it or commit it to GitHub
- Bot token in `.env` is sensitive - treat it like a password
- Member data stored locally on your machine/Replit
- No data sent to external servers

## Support

For issues:
1. Check the **Troubleshooting** section above
2. Open a GitHub issue: https://github.com/peterJnumber1/telegram-inactive-user-bot/issues
3. Check that your bot token is correct in `.env`

## License

MIT License - feel free to use and modify!

---

**Made with ❤️ for tracking inactive members in Telegram groups**
