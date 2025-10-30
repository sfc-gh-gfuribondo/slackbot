# 🚀 Create Your Slack App - Step-by-Step Guide

Follow this guide to create and configure your Slack app in about 10 minutes.

## 📋 Before You Start

Open this URL in your browser: **https://api.slack.com/apps**

You'll need:
- [ ] Admin access to your Slack workspace (or permission to install apps)
- [ ] This guide open as reference

---

## Step 1: Create the App (2 minutes)

1. Go to https://api.slack.com/apps
2. Click the green **"Create New App"** button
3. Choose **"From scratch"**
4. Fill in:
   - **App Name**: `Synthea Cortex Bot` (or any name you prefer)
   - **Pick a workspace**: Select your workspace from dropdown
5. Click **"Create App"**

✅ Your app is created! Now let's configure it...

---

## Step 2: Configure OAuth & Permissions (3 minutes)

1. In the left sidebar, click **"OAuth & Permissions"**

2. Scroll down to **"Scopes"** section

3. Under **"Bot Token Scopes"**, click **"Add an OAuth Scope"**

4. Add these 7 scopes ONE BY ONE:
   ```
   ✓ app_mentions:read
   ✓ chat:write
   ✓ commands
   ✓ im:history
   ✓ im:read
   ✓ im:write
   ✓ users:read
   ```

5. Scroll to the top of the page

6. Click **"Install to Workspace"**

7. Click **"Allow"**

8. 🎯 **COPY YOUR BOT TOKEN**
   - Look for **"Bot User OAuth Token"**
   - It starts with `xoxb-`
   - Click **"Copy"**
   - Paste it somewhere safe (you'll need it soon!)

---

## Step 3: Enable Socket Mode (2 minutes)

1. In the left sidebar, click **"Socket Mode"**

2. Toggle **"Enable Socket Mode"** to **ON**

3. A popup appears to create an app-level token:
   - **Token Name**: `socket-token`
   - **Scope**: `connections:write` (should be pre-selected)
   - Click **"Generate"**

4. 🎯 **COPY YOUR APP TOKEN**
   - It starts with `xapp-`
   - Click **"Copy"**
   - Paste it somewhere safe (you'll need it soon!)

5. Click **"Done"**

---

## Step 4: Configure Event Subscriptions (2 minutes)

1. In the left sidebar, click **"Event Subscriptions"**

2. Toggle **"Enable Events"** to **ON**

3. Scroll down to **"Subscribe to bot events"**

4. Click **"Add Bot User Event"** and add these 3 events:
   ```
   ✓ app_mention
   ✓ message.im
   ✓ app_home_opened
   ```

5. Click **"Save Changes"** at the bottom right

---

## Step 5: Create Slash Commands (2 minutes)

1. In the left sidebar, click **"Slash Commands"**

2. Click **"Create New Command"**

### First Command:
- **Command**: `/cortex`
- **Short Description**: `Ask Synthea Cortex Agent a question`
- **Usage Hint**: `[your question]`
- Click **"Save"**

### Second Command:
3. Click **"Create New Command"** again

- **Command**: `/cortex-reset`
- **Short Description**: `Reset conversation history`
- **Usage Hint**: (leave blank)
- Click **"Save"**

---

## Step 6: Configure App Home (1 minute)

1. In the left sidebar, click **"App Home"**

2. Scroll to **"Show Tabs"** section

3. Make sure these are enabled:
   - ✅ **Home Tab** - Toggle ON
   - ✅ **Messages Tab** - Toggle ON

4. Check the box:
   - ✅ **"Allow users to send Slash commands and messages from the messages tab"**

5. (Optional) Under **"Your App's Presence"**, you can customize:
   - **Display Name**: Synthea Bot
   - **Default Username**: synthea-bot

---

## ✅ Slack App Configuration Complete!

You should now have:
- ✅ App created and installed
- ✅ Bot Token (xoxb-...)
- ✅ App Token (xapp-...)
- ✅ OAuth scopes configured
- ✅ Socket Mode enabled
- ✅ Events subscribed
- ✅ Slash commands created
- ✅ App Home configured

---

## 🔐 Step 7: Add Tokens to .env File

Now let's add your tokens to the bot configuration:

```bash
# Open the .env file
nano .env
```

Find these two lines:
```bash
SLACK_BOT_TOKEN=xoxb-your-bot-token-here
SLACK_APP_TOKEN=xapp-your-app-token-here
```

Replace them with your actual tokens:
```bash
SLACK_BOT_TOKEN=xoxb-YOUR-BOT-TOKEN-HERE
SLACK_APP_TOKEN=xapp-YOUR-APP-TOKEN-HERE
```

**Save the file:**
- Press `Ctrl+X`
- Press `Y` to confirm
- Press `Enter`

---

## 🚀 Step 8: Start Your Bot!

```bash
./start_bot.sh
```

You should see:
```
================================
Snowflake Cortex Slack Bot
================================

Activating virtual environment...
Loading environment variables...
Testing Snowflake connection...
✓ Snowflake connection successful!

================================
Starting Slack Bot...
================================

INFO - Starting Snowflake Cortex Slack Bot...
INFO - Successfully connected to Snowflake (version: X.XX.X)
INFO - ⚡️ Bolt app is running!
```

---

## 🧪 Step 9: Test Your Bot in Slack

### Test 1: Send a Direct Message

1. Open Slack
2. In the left sidebar, click **"Apps"**
3. Find your bot (e.g., "Synthea Cortex Bot")
4. Click on it to open a DM
5. Send a message:
   ```
   Hello! What can you help me with?
   ```

### Test 2: Use in a Channel

1. Go to any channel (or create a test channel)
2. Invite your bot:
   ```
   /invite @Synthea Cortex Bot
   ```
3. Mention it:
   ```
   @Synthea Cortex Bot What patient data is available?
   ```

### Test 3: Use Slash Command

In any channel or DM:
```
/cortex Tell me about synthea data
```

### Test 4: Check Home Tab

1. Click on your bot's name in Slack
2. Click the **"Home"** tab
3. You should see a welcome message

---

## 🎉 Success!

Your Slack bot is now live and connected to your Snowflake Cortex Agent!

### What You Can Do:

**Ask questions about your data:**
```
What patient demographics are available?
Show me the most common conditions
Analyze patient age distribution
```

**Have conversations:**
The bot remembers context, so you can ask follow-ups:
```
You: Show me patient data
Bot: [Responds with info]
You: Can you filter that by age?
Bot: [Understands and filters]
```

**Reset conversation:**
```
/cortex-reset
```

---

## 🐛 Troubleshooting

### Bot doesn't respond

**Check 1: Is the bot running?**
- Look at your terminal where you ran `./start_bot.sh`
- You should see `⚡️ Bolt app is running!`

**Check 2: Are tokens correct?**
```bash
# Verify tokens are set
cat .env | grep SLACK
```

**Check 3: Socket Mode enabled?**
- Go back to api.slack.com/apps
- Click your app
- Click "Socket Mode"
- Make sure it's ON

**Check 4: Events saved?**
- Go to "Event Subscriptions"
- Make sure you clicked "Save Changes"

### "Missing required environment variables"

```bash
# Check what's in your .env
cat .env

# Make sure tokens don't still say "your-bot-token-here"
```

### Bot responds but gives errors

Check the terminal output for specific errors:
- Snowflake connection issues?
- Cortex Agent not found?
- Permission errors?

Run the connection test:
```bash
source venv/bin/activate
python3 test_connection.py
```

---

## 📚 Quick Reference

### Your Configuration:
- **Snowflake Account**: SFSENORTHAMERICA-DEMO_GFURIBONDO
- **Database**: XR4TI
- **Schema**: PUBLIC
- **Cortex Agent**: synthea_sv
- **Auth Method**: Key Pair (JWT)

### Bot Commands:
- **DM the bot**: Direct message for private chat
- **@mention**: `@BotName your question`
- **Slash command**: `/cortex your question`
- **Reset**: `/cortex-reset`

### Useful Links:
- **Slack API Dashboard**: https://api.slack.com/apps
- **Your App**: https://api.slack.com/apps → Click your app name
- **Socket Mode**: Your app → Socket Mode
- **OAuth Scopes**: Your app → OAuth & Permissions

---

## 🎊 You're All Set!

Enjoy chatting with your Snowflake Cortex Agent through Slack!

Need help? Check:
- `README.md` - Full documentation
- `DEPLOYMENT_SUMMARY.md` - Deployment overview
- `SLACK_SETUP.md` - Detailed Slack setup

**Questions about synthea data?** Try asking:
- "What patient information is available?"
- "Show me patient demographics"
- "What are the most common diagnoses?"
- "Analyze patient conditions by age group"

Happy chatting! 🤖✨

