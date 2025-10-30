# Quick Start Guide - Synthea SV Cortex Agent

Your Snowflake Cortex Agent `synthea_sv` is already configured in the `demo_gfuribondo` account. Here's how to get the bot running quickly:

## Step 1: Install Dependencies (5 minutes)

```bash
cd /Users/gfuribondo/Cursor/slackbot

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

## Step 2: Configure Slack App (10 minutes)

1. Go to https://api.slack.com/apps and click **Create New App**
2. Choose **From scratch**
3. Name it something like "Synthea Assistant" and select your workspace

### OAuth & Permissions
- Navigate to **OAuth & Permissions**
- Add these Bot Token Scopes:
  - `app_mentions:read`
  - `chat:write`
  - `commands`
  - `im:history`
  - `im:read`
  - `im:write`
  - `users:read`
- Click **Install to Workspace**
- Copy the **Bot User OAuth Token** (starts with `xoxb-`)

### Socket Mode
- Navigate to **Socket Mode**
- Enable Socket Mode
- Click **Generate Token** with scope `connections:write`
- Copy the **App-Level Token** (starts with `xapp-`)

### Event Subscriptions
- Navigate to **Event Subscriptions**
- Enable Events
- Under **Subscribe to bot events**, add:
  - `app_mention`
  - `message.im`
  - `app_home_opened`
- Click **Save Changes**

### Slash Commands
- Navigate to **Slash Commands**
- Create `/cortex` with description: "Ask Synthea Cortex Agent a question"
- Create `/cortex-reset` with description: "Reset conversation history"

### App Home
- Navigate to **App Home**
- Enable **Home Tab**
- Enable **Messages Tab**
- Check **Allow users to send Slash commands and messages from the messages tab**

## Step 3: Set Up Environment Variables (2 minutes)

Create a `.env` file:

```bash
# Copy the example
cp config.env.example .env

# Edit the file
nano .env  # or use your preferred editor
```

Fill in these values:

```bash
# Slack tokens from Step 2
SLACK_BOT_TOKEN=xoxb-your-actual-token-here
SLACK_APP_TOKEN=xapp-your-actual-token-here

# Snowflake - already configured for your agent
SNOWFLAKE_ACCOUNT=demo_gfuribondo
SNOWFLAKE_USER=your-snowflake-username
SNOWFLAKE_PASSWORD=your-snowflake-password
SNOWFLAKE_WAREHOUSE=your-warehouse-name
SNOWFLAKE_DATABASE=your-database-name
SNOWFLAKE_SCHEMA=your-schema-name
SNOWFLAKE_ROLE=your-role-name  # optional

# Your Cortex Agent
SNOWFLAKE_CORTEX_AGENT=synthea_sv
```

## Step 4: Run the Bot (1 minute)

```bash
# Load environment variables
export $(cat .env | xargs)

# Start the bot
python app.py
```

You should see:
```
INFO - Starting Snowflake Cortex Slack Bot...
INFO - Successfully connected to Snowflake (version: X.XX.X)
INFO - ⚡️ Bolt app is running!
```

## Step 5: Test It Out!

### In Slack:

**Send a DM to your bot:**
```
Hello!
```

**Or mention it in a channel:**
```
@Synthea Assistant What data do you have access to?
```

**Or use the slash command:**
```
/cortex Tell me about synthea data
```

## Troubleshooting

### "Missing required environment variables"
```bash
# Make sure to export the variables:
export $(cat .env | xargs)
```

### "Failed to connect to Snowflake"
- Double-check your Snowflake credentials
- Verify your warehouse is running
- Ensure your user has access to the database/schema where `synthea_sv` is located

### "Bot doesn't respond in Slack"
- Check that Socket Mode is enabled
- Verify all OAuth scopes are added
- Make sure the app is installed to your workspace
- Check that Event Subscriptions are saved

### Need to see the agent details?
Connect to Snowflake and run:
```sql
SHOW CORTEX SEARCH SERVICES;
-- or
DESC CORTEX SEARCH SERVICE synthea_sv;
```

## What's Next?

- Customize the bot's responses in `app.py`
- Modify the Cortex query logic in `snowflake_cortex.py`
- Add custom slash commands for specific queries
- Deploy to a server for 24/7 availability

## Synthea SV Agent Context

Since you're using the `synthea_sv` agent (which appears to be related to synthetic health data), you can ask questions like:

- "What patient data do you have?"
- "Show me statistics on patient conditions"
- "Analyze patient demographics"
- "What are the most common diagnoses?"

The bot will maintain context, so you can have natural follow-up conversations!

---

**Need help?** Check the full README.md for detailed documentation and advanced configuration options.

