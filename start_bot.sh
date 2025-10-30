#!/bin/bash
# Start the Snowflake Cortex Slack Bot

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}Snowflake Cortex Slack Bot${NC}"
echo -e "${BLUE}================================${NC}\n"

# Check if we're in the right directory
if [ ! -f "app.py" ]; then
    echo -e "${RED}Error: app.py not found. Please run this script from the slackbot directory.${NC}"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment not found. Creating one...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
echo -e "${BLUE}Activating virtual environment...${NC}"
source venv/bin/activate

# Check for .env file
if [ ! -f ".env" ]; then
    echo -e "${RED}Error: .env file not found!${NC}"
    echo -e "${YELLOW}Please create a .env file with your Slack and Snowflake credentials.${NC}"
    echo -e "${YELLOW}See SLACK_SETUP.md for instructions.${NC}"
    exit 1
fi

# Load environment variables
echo -e "${BLUE}Loading environment variables...${NC}"
export $(cat .env | grep -v '^#' | xargs)

# Check required environment variables
REQUIRED_VARS=(
    "SLACK_BOT_TOKEN"
    "SLACK_APP_TOKEN"
    "SNOWFLAKE_ACCOUNT"
    "SNOWFLAKE_USER"
    "SNOWFLAKE_WAREHOUSE"
    "SNOWFLAKE_DATABASE"
    "SNOWFLAKE_SCHEMA"
    "SNOWFLAKE_CORTEX_AGENT"
    "SNOWFLAKE_PRIVATE_KEY_PATH"
)

MISSING_VARS=()
for var in "${REQUIRED_VARS[@]}"; do
    if [ -z "${!var}" ] || [ "${!var}" = "xoxb-your-bot-token-here" ] || [ "${!var}" = "xapp-your-app-token-here" ]; then
        MISSING_VARS+=("$var")
    fi
done

if [ ${#MISSING_VARS[@]} -ne 0 ]; then
    echo -e "${RED}Error: Missing or incomplete environment variables:${NC}"
    for var in "${MISSING_VARS[@]}"; do
        echo -e "  ${YELLOW}- $var${NC}"
    done
    echo -e "\n${YELLOW}Please update your .env file. See SLACK_SETUP.md for instructions.${NC}"
    exit 1
fi

# Test Snowflake connection
echo -e "${BLUE}Testing Snowflake connection...${NC}"
if python3 test_connection.py; then
    echo -e "${GREEN}✓ Snowflake connection successful!${NC}\n"
else
    echo -e "${RED}✗ Snowflake connection failed. Please check your credentials.${NC}"
    exit 1
fi

# Start the bot
echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}Starting Slack Bot...${NC}"
echo -e "${GREEN}================================${NC}\n"
echo -e "${YELLOW}Press Ctrl+C to stop the bot${NC}\n"

python3 app.py

