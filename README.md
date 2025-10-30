# Snowflake Cortex Slack Bot

A Slack bot that integrates with Snowflake Cortex Agent to provide an interactive chat experience for querying and analyzing your Snowflake data directly from Slack.

## Features

- 🤖 **Direct Messages**: Chat with the bot via DM for private conversations
- 💬 **Channel Mentions**: Mention the bot in any channel to get responses
- ⚡ **Slash Commands**: Use `/cortex` for quick queries
- 🧠 **Context Awareness**: Maintains conversation history for follow-up questions
- 🔄 **Reset Conversations**: Clear history with `/cortex-reset`
- 🏠 **Home Tab**: Informative app home with usage instructions

## Prerequisites

1. **Slack Workspace**: Admin access to install apps
2. **Snowflake Account**: Active account with Cortex Agent configured
3. **Python 3.8+**: For running the bot

## Setup Instructions

### 1. Snowflake Cortex Agent Setup

First, ensure you have a Cortex Agent configured in your Snowflake account:

```sql
-- Example: Create a Cortex Search Service (adjust based on your needs)
CREATE CORTEX SEARCH SERVICE my_cortex_agent
  ON table_name
  WAREHOUSE = my_warehouse
  TARGET_LAG = '1 hour'
  AS (
    SELECT column1, column2, column3
    FROM my_table
  );
```

### 2. Slack App Configuration

1. Go to [api.slack.com/apps](https://api.slack.com/apps) and create a new app
2. Choose "From scratch" and give it a name
3. **OAuth & Permissions**: Add these Bot Token Scopes:
   - `app_mentions:read`
   - `chat:write`
   - `commands`
   - `im:history`
   - `im:read`
   - `im:write`
   - `users:read`

4. **Socket Mode**: 
   - Enable Socket Mode
   - Generate an App-Level Token with `connections:write` scope

5. **Event Subscriptions**:
   - Enable Events
   - Subscribe to bot events:
     - `app_mention`
     - `message.im`
     - `app_home_opened`

6. **Slash Commands**: Create these commands:
   - `/cortex` - Description: "Ask Snowflake Cortex Agent a question"
   - `/cortex-reset` - Description: "Reset conversation history"

7. **Install App**: Install the app to your workspace and save the tokens

### 3. Local Setup

1. **Clone and Navigate to Project**:
```bash
cd /path/to/slackbot
```

2. **Create Virtual Environment**:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install Dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure Environment Variables**:
```bash
cp .env.example .env
```

Edit `.env` with your actual credentials:
- Get `SLACK_BOT_TOKEN` from "OAuth & Permissions" (starts with `xoxb-`)
- Get `SLACK_APP_TOKEN` from "Basic Information" → "App-Level Tokens" (starts with `xapp-`)
- Fill in your Snowflake credentials

5. **Load Environment Variables**:
```bash
# Add this to your .zshrc or .bashrc, or run before starting the bot
export $(cat .env | xargs)
```

### 4. Run the Bot

```bash
python app.py
```

You should see:
```
INFO - Starting Snowflake Cortex Slack Bot...
INFO - Successfully connected to Snowflake (version: X.XX.X)
INFO - ⚡️ Bolt app is running!
```

## Usage

### Direct Messages
Simply send a DM to the bot:
```
User: What were our top sales last quarter?
Bot: Based on the data, your top sales last quarter were...
```

### Channel Mentions
Mention the bot in any channel where it's added:
```
User: @Cortex Bot analyze our customer trends
Bot: Here's an analysis of your customer trends...
```

### Slash Commands
Use commands for quick access:
```
/cortex What is our current inventory status?
```

Reset conversation:
```
/cortex-reset
```

### Home Tab
Click on the bot's name to see the Home tab with:
- Welcome message
- Usage instructions
- Tips and features

## Architecture

```
┌─────────────┐
│   Slack     │
│  (Events)   │
└──────┬──────┘
       │
       │ Socket Mode
       │
┌──────▼──────┐
│   app.py    │
│ (Slack Bot) │
└──────┬──────┘
       │
       │ API Calls
       │
┌──────▼──────────────┐
│ snowflake_cortex.py │
│  (Cortex Client)    │
└──────┬──────────────┘
       │
       │ Connector
       │
┌──────▼──────────┐
│   Snowflake     │
│ Cortex Agent    │
└─────────────────┘
```

## File Structure

```
slackbot/
├── app.py                    # Main Slack bot application
├── snowflake_cortex.py       # Snowflake Cortex integration
├── requirements.txt          # Python dependencies
├── .env.example             # Environment variables template
├── .env                     # Your actual environment variables (git-ignored)
└── README.md               # This file
```

## Configuration

### Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `SLACK_BOT_TOKEN` | Slack bot OAuth token | `xoxb-***` |
| `SLACK_APP_TOKEN` | Slack app-level token | `xapp-***` |
| `SNOWFLAKE_ACCOUNT` | Snowflake account identifier | `abc12345.us-east-1` |
| `SNOWFLAKE_USER` | Snowflake username | `myuser` |
| `SNOWFLAKE_PASSWORD` | Snowflake password | `mypassword` |
| `SNOWFLAKE_WAREHOUSE` | Snowflake warehouse | `COMPUTE_WH` |
| `SNOWFLAKE_DATABASE` | Snowflake database | `MY_DATABASE` |
| `SNOWFLAKE_SCHEMA` | Snowflake schema | `PUBLIC` |
| `SNOWFLAKE_ROLE` | Snowflake role (optional) | `ANALYST` |
| `SNOWFLAKE_CORTEX_AGENT` | Cortex agent name | `my_cortex_agent` |

## Troubleshooting

### Bot doesn't respond
- Check that Socket Mode is enabled
- Verify all required OAuth scopes are added
- Ensure environment variables are loaded
- Check logs for error messages

### Snowflake connection errors
- Verify credentials in `.env`
- Ensure warehouse is running
- Check network connectivity to Snowflake
- Verify Cortex Agent exists and is accessible

### "Missing required environment variables"
```bash
# Make sure to load environment variables:
export $(cat .env | xargs)
# Or use python-dotenv in your code
```

## Deployment

For production deployment, consider:

1. **Docker**: Containerize the application
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

2. **Cloud Hosting**: Deploy to AWS, GCP, Azure, or Heroku
3. **Environment Management**: Use secrets managers for credentials
4. **Logging**: Configure proper logging and monitoring
5. **Error Handling**: Implement retry logic and graceful degradation

## Security Best Practices

- Never commit `.env` files to version control
- Use environment variables or secrets managers for credentials
- Rotate tokens and passwords regularly
- Limit Snowflake role permissions to minimum required
- Enable Slack's IP allowlisting if available
- Monitor bot usage and set up alerts

## Customization

### Modify Cortex Query Logic
Edit `snowflake_cortex.py` → `chat()` method to customize how queries are sent to Cortex.

### Add New Commands
Add new slash commands in `app.py`:
```python
@app.command("/your-command")
def handle_your_command(ack, respond, command):
    ack()
    # Your logic here
    respond("Response")
```

### Customize Home Tab
Modify the `update_home_tab()` function in `app.py` to change the home screen.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## License

MIT License - feel free to use this code for your own projects.

## Support

For issues and questions:
- Slack API: [api.slack.com/docs](https://api.slack.com/docs)
- Snowflake Cortex: [docs.snowflake.com/cortex](https://docs.snowflake.com/en/user-guide/snowflake-cortex)
- Python Slack SDK: [github.com/slackapi/python-slack-sdk](https://github.com/slackapi/python-slack-sdk)

