import os
import logging
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from snowflake_cortex import SnowflakeCortexClient

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Slack app
app = App(token=os.environ.get("SLACK_BOT_TOKEN"))

# Initialize Snowflake Cortex client with PAT or key pair authentication
cortex_client = SnowflakeCortexClient(
    account=os.environ.get("SNOWFLAKE_ACCOUNT"),
    user=os.environ.get("SNOWFLAKE_USER"),
    warehouse=os.environ.get("SNOWFLAKE_WAREHOUSE"),
    database=os.environ.get("SNOWFLAKE_DATABASE"),
    schema=os.environ.get("SNOWFLAKE_SCHEMA"),
    agent_name=os.environ.get("SNOWFLAKE_CORTEX_AGENT"),
    pat_token=os.environ.get("SNOWFLAKE_PAT"),  # Personal Access Token
    password=os.environ.get("SNOWFLAKE_PASSWORD"),  # Optional - use if no PAT/key
    private_key_path=os.environ.get("SNOWFLAKE_PRIVATE_KEY_PATH"),
    private_key_passphrase=os.environ.get("SNOWFLAKE_PRIVATE_KEY_PASSPHRASE"),
    role=os.environ.get("SNOWFLAKE_ROLE")
)

# Store conversation history per user
conversation_history = {}


@app.event("app_mention")
def handle_app_mention(event, say, client):
    """Handle when the bot is mentioned in a channel"""
    try:
        user_id = event['user']
        channel_id = event['channel']
        text = event['text']
        thread_ts = event.get('thread_ts', event['ts'])
        
        # Remove bot mention from text
        bot_user_id = client.auth_test()['user_id']
        user_message = text.replace(f'<@{bot_user_id}>', '').strip()
        
        # Send typing indicator
        client.chat_postMessage(
            channel=channel_id,
            thread_ts=thread_ts,
            text="Thinking... 🤔"
        )
        
        # Get or create conversation history for this thread
        if thread_ts not in conversation_history:
            conversation_history[thread_ts] = []
        
        # Add user message to history
        conversation_history[thread_ts].append({
            "role": "user",
            "content": user_message
        })
        
        # Query Snowflake Cortex Agent
        response = cortex_client.chat(
            message=user_message,
            conversation_id=thread_ts,
            history=conversation_history[thread_ts]
        )
        
        # Add assistant response to history
        conversation_history[thread_ts].append({
            "role": "assistant",
            "content": response['message']
        })
        
        # Send response
        say(
            text=response['message'],
            thread_ts=thread_ts
        )
        
        logger.info(f"Responded to user {user_id} in channel {channel_id}")
        
    except Exception as e:
        logger.error(f"Error handling app mention: {str(e)}", exc_info=True)
        say(
            text=f"Sorry, I encountered an error: {str(e)}",
            thread_ts=thread_ts
        )


@app.event("message")
def handle_direct_message(event, say, client):
    """Handle direct messages to the bot"""
    try:
        # Ignore bot messages and threaded messages
        if event.get('subtype') or event.get('bot_id'):
            return
        
        # Only respond to DMs (channel type is 'im')
        channel_type = event.get('channel_type')
        if channel_type != 'im':
            return
        
        user_id = event['user']
        channel_id = event['channel']
        text = event['text']
        thread_ts = event.get('thread_ts', event['ts'])
        
        # Send typing indicator
        client.chat_postMessage(
            channel=channel_id,
            text="Thinking... 🤔"
        )
        
        # Get or create conversation history for this user
        conversation_key = f"dm_{user_id}"
        if conversation_key not in conversation_history:
            conversation_history[conversation_key] = []
        
        # Add user message to history
        conversation_history[conversation_key].append({
            "role": "user",
            "content": text
        })
        
        # Query Snowflake Cortex Agent
        response = cortex_client.chat(
            message=text,
            conversation_id=conversation_key,
            history=conversation_history[conversation_key]
        )
        
        # Add assistant response to history
        conversation_history[conversation_key].append({
            "role": "assistant",
            "content": response['message']
        })
        
        # Send response
        say(text=response['message'])
        
        logger.info(f"Responded to DM from user {user_id}")
        
    except Exception as e:
        logger.error(f"Error handling direct message: {str(e)}", exc_info=True)
        say(text=f"Sorry, I encountered an error: {str(e)}")


@app.command("/cortex")
def handle_cortex_command(ack, respond, command):
    """Handle /cortex slash command"""
    try:
        ack()
        
        user_id = command['user_id']
        text = command['text']
        
        if not text:
            respond("Please provide a question or command. Example: `/cortex What is our sales data?`")
            return
        
        # Create a unique conversation ID for slash commands
        conversation_key = f"slash_{user_id}"
        if conversation_key not in conversation_history:
            conversation_history[conversation_key] = []
        
        # Add user message to history
        conversation_history[conversation_key].append({
            "role": "user",
            "content": text
        })
        
        # Query Snowflake Cortex Agent
        response = cortex_client.chat(
            message=text,
            conversation_id=conversation_key,
            history=conversation_history[conversation_key]
        )
        
        # Add assistant response to history
        conversation_history[conversation_key].append({
            "role": "assistant",
            "content": response['message']
        })
        
        # Send response
        respond(response['message'])
        
        logger.info(f"Responded to slash command from user {user_id}")
        
    except Exception as e:
        logger.error(f"Error handling slash command: {str(e)}", exc_info=True)
        respond(f"Sorry, I encountered an error: {str(e)}")


@app.command("/cortex-reset")
def handle_reset_command(ack, respond, command):
    """Reset conversation history"""
    try:
        ack()
        user_id = command['user_id']
        
        # Clear all conversation histories for this user
        keys_to_clear = [k for k in conversation_history.keys() if user_id in k]
        for key in keys_to_clear:
            del conversation_history[key]
        
        respond("✅ Your conversation history has been reset!")
        logger.info(f"Reset conversation history for user {user_id}")
        
    except Exception as e:
        logger.error(f"Error resetting conversation: {str(e)}", exc_info=True)
        respond(f"Sorry, I encountered an error: {str(e)}")


@app.event("app_home_opened")
def update_home_tab(client, event):
    """Update the app home tab when a user opens it"""
    try:
        user_id = event["user"]
        
        client.views_publish(
            user_id=user_id,
            view={
                "type": "home",
                "blocks": [
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "*Welcome to Snowflake Cortex Bot! 🤖*"
                        }
                    },
                    {
                        "type": "divider"
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "I'm powered by Snowflake Cortex AI and can help you with:\n\n• Answering questions about your data\n• Running analytics queries\n• Providing insights from your Snowflake database\n\n*How to interact with me:*\n• Send me a direct message\n• Mention me in a channel: `@Cortex Bot`\n• Use the `/cortex` command\n• Use `/cortex-reset` to clear conversation history"
                        }
                    },
                    {
                        "type": "divider"
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "💡 *Tip:* I remember the context of our conversation, so you can ask follow-up questions!"
                        }
                    }
                ]
            }
        )
    except Exception as e:
        logger.error(f"Error updating home tab: {str(e)}", exc_info=True)


def main():
    """Start the Slack bot"""
    try:
        # Validate required environment variables
        required_vars = [
            "SLACK_BOT_TOKEN",
            "SLACK_APP_TOKEN",
            "SNOWFLAKE_ACCOUNT",
            "SNOWFLAKE_USER",
            "SNOWFLAKE_WAREHOUSE",
            "SNOWFLAKE_DATABASE",
            "SNOWFLAKE_SCHEMA",
            "SNOWFLAKE_CORTEX_AGENT"
        ]
        
        missing_vars = [var for var in required_vars if not os.environ.get(var)]
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        # Check for authentication method (PAT, password, or private key)
        has_pat = os.environ.get("SNOWFLAKE_PAT")
        has_password = os.environ.get("SNOWFLAKE_PASSWORD")
        has_private_key = os.environ.get("SNOWFLAKE_PRIVATE_KEY_PATH")
        
        if not has_pat and not has_password and not has_private_key:
            raise ValueError("One of SNOWFLAKE_PAT, SNOWFLAKE_PASSWORD, or SNOWFLAKE_PRIVATE_KEY_PATH must be provided")
        
        logger.info("Starting Snowflake Cortex Slack Bot...")
        
        # Start the bot using Socket Mode
        handler = SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"])
        handler.start()
        
    except Exception as e:
        logger.error(f"Failed to start bot: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    main()

