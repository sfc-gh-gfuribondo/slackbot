# Slack Bot Setup Guide

Quick guide to set up your Slack bot to connect with Snowflake Cortex Agent `synthea_sv`.

## Prerequisites ✅

- [x] Snowflake connection configured (using `sql_executor_keypair`)
- [x] Python dependencies installed
- [ ] Slack App created and configured (follow steps below)

## Step 1: Create Slack App (10 minutes)

### 1.1 Create the App

1. Go to https://api.slack.com/apps
2. Click **"Create New App"**
3. Choose **"From scratch"**
4. App Name: `Synthea Cortex Bot` (or your preferred name)
5. Select your workspace
6. Click **"Create App"**

### 1.2 Configure OAuth & Permissions

1. In the left sidebar, go to **"OAuth & Permissions"**
2. Scroll to **"Scopes"** section
3. Under **"Bot Token Scopes"**, click **"Add an OAuth Scope"** and add these:

```
app_mentions:read      - Listen for @mentions
chat:write            - Send messages
commands              - Use slash commands
im:history            - Read DM history
im:read               - View DM info
im:write              - Send DMs
users:read            - View user info
```

4. Scroll to the top and click **"Install to Workspace"**
5. Click **"Allow"**
6. **Copy the "Bot User OAuth Token"** (starts with `xoxb-`)
   - Save this - you'll need it for your `.env` file

### 1.3 Enable Socket Mode

1. In the left sidebar, go to **"Socket Mode"**
2. Toggle **"Enable Socket Mode"** to ON
3. You'll be prompted to create an app-level token:
   - Token Name: `socket-token`
   - Scope: `connections:write`
   - Click **"Generate"**
4. **Copy the token** (starts with `xapp-`)
   - Save this - you'll need it for your `.env` file
5. Click **"Done"**

### 1.4 Configure Event Subscriptions

1. In the left sidebar, go to **"Event Subscriptions"**
2. Toggle **"Enable Events"** to ON
3. Under **"Subscribe to bot events"**, click **"Add Bot User Event"** and add:

```
app_mention           - When someone mentions your bot
message.im            - Messages sent to your bot via DM
app_home_opened       - When someone opens your bot's home
```

4. Click **"Save Changes"**

### 1.5 Create Slash Commands

1. In the left sidebar, go to **"Slash Commands"**
2. Click **"Create New Command"**

**First Command:**
- Command: `/cortex`
- Short Description: `Ask Synthea Cortex Agent a question`
- Usage Hint: `[your question]`
- Click **"Save"**

**Second Command:**
- Click **"Create New Command"** again
- Command: `/cortex-reset`
- Short Description: `Reset conversation history`
- Click **"Save"**

### 1.6 Configure App Home

1. In the left sidebar, go to **"App Home"**
2. Under **"Show Tabs"**:
   - Check **"Home Tab"** - Enabled
   - Check **"Messages Tab"** - Enabled
3. Check the box: **"Allow users to send Slash commands and messages from the messages tab"**
4. Click **"Save Changes"**

## Step 2: Configure Environment Variables

Your `.env` file should already be partially configured. Update it with your Slack tokens:

```bash
# Edit the .env file
nano .env
```

Update these two lines with the tokens you copied:

```bash
SLACK_BOT_TOKEN=xoxb-YOUR-ACTUAL-TOKEN-HERE
SLACK_APP_TOKEN=xapp-YOUR-ACTUAL-TOKEN-HERE
```

Save the file (Ctrl+X, then Y, then Enter if using nano).

Your `.env` file should look like this:

```bash
# Slack Configuration
SLACK_BOT_TOKEN=xoxb-YOUR-BOT-TOKEN-HERE
SLACK_APP_TOKEN=xapp-YOUR-APP-TOKEN-HERE

# Snowflake Configuration (already configured)
SNOWFLAKE_ACCOUNT=SFSENORTHAMERICA-DEMO_GFURIBONDO
SNOWFLAKE_USER=GFURIBONDO
SNOWFLAKE_WAREHOUSE=COMPUTE_WH
SNOWFLAKE_DATABASE=XR4TI
SNOWFLAKE_SCHEMA=PUBLIC
SNOWFLAKE_ROLE=ACCOUNTADMIN

# Key Pair Authentication (already configured)
SNOWFLAKE_PRIVATE_KEY_PATH=/Users/gfuribondo/Cursor/SQLExecutor/.snowflake/rsa_key.p8
SNOWFLAKE_PRIVATE_KEY_PASSPHRASE=

# Snowflake Cortex Agent (already configured)
SNOWFLAKE_CORTEX_AGENT=synthea_sv
```

## Step 3: Start the Bot

```bash
# Make the start script executable
chmod +x start_bot.sh

# Run the bot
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

Press Ctrl+C to stop the bot

INFO - Starting Snowflake Cortex Slack Bot...
INFO - Successfully connected to Snowflake (version: X.XX.X)
INFO - ⚡️ Bolt app is running!
```

## Step 4: Test Your Bot in Slack

### Test 1: Direct Message

1. In Slack, click on **"Apps"** in the sidebar
2. Find your bot (e.g., "Synthea Cortex Bot")
3. Send it a message:

```
Hello! What data do you have access to?
```

### Test 2: Channel Mention

1. Add your bot to a channel:
   - In the channel, type `/invite @Synthea Cortex Bot`
2. Mention the bot:

```
@Synthea Cortex Bot Tell me about synthea data
```

### Test 3: Slash Command

In any channel or DM:

```
/cortex What patient information is available?
```

### Test 4: Home Tab

1. Click on your bot's name
2. Click the **"Home"** tab
3. You should see a welcome message with instructions

## Troubleshooting

### Bot doesn't respond

1. **Check the bot is running**: Look at your terminal where you ran `./start_bot.sh`
2. **Check Socket Mode is enabled**: Go to Slack API → Socket Mode
3. **Verify tokens**: Make sure you copied the full tokens to `.env`
4. **Check scopes**: Ensure all OAuth scopes are added
5. **Save changes**: Make sure you clicked "Save Changes" after each configuration

### "Missing required environment variables"

```bash
# Make sure environment variables are loaded
export $(cat .env | grep -v '^#' | xargs)

# Or just run the start script which does this automatically
./start_bot.sh
```

### Snowflake connection errors

If Snowflake connection fails:
- Verify your private key exists: `ls -la /Users/gfuribondo/Cursor/SQLExecutor/.snowflake/rsa_key.p8`
- Test manually: `python3 test_connection.py`
- Check your warehouse is running in Snowflake

### Bot responds but gives errors

Check the terminal output for error messages. Common issues:
- Cortex Agent `synthea_sv` may not exist or you don't have access
- Database/schema permissions
- Warehouse not running

## Example Conversations

### Healthcare Data Questions

```
You: What patient data is available in the system?
Bot: [Analyzes synthea data and responds with available patient information]

You: Can you show me statistics on patient demographics?
Bot: [Provides demographic statistics from the data]

You: What are the most common conditions?
Bot: [Lists common patient conditions from the data]
```

### Follow-up Questions

The bot remembers context, so you can ask follow-ups:

```
You: Tell me about patient conditions
Bot: [Provides information about conditions]

You: Can you break that down by age group?
Bot: [Understands "that" refers to conditions and provides age breakdown]
```

### Reset Conversation

If you want to start fresh:

```
/cortex-reset
```

## Running in Background

To keep the bot running when you close your terminal:

```bash
# Install tmux if not already installed
brew install tmux

# Start a tmux session
tmux new -s cortex-bot

# Run the bot
./start_bot.sh

# Detach from session: Press Ctrl+B, then D

# To reattach later
tmux attach -t cortex-bot
```

Or use `nohup`:

```bash
nohup ./start_bot.sh > bot.log 2>&1 &
```

## Next Steps

- Customize bot responses in `app.py`
- Modify Cortex queries in `snowflake_cortex.py`
- Add custom commands for specific queries
- Deploy to a server for 24/7 availability

## Support Resources

- Slack API Documentation: https://api.slack.com/docs
- Snowflake Cortex: https://docs.snowflake.com/en/user-guide/snowflake-cortex
- Python Slack SDK: https://slack.dev/python-slack-sdk/

---

**Happy chatting with your Snowflake Cortex Agent! 🤖**

