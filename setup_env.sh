#!/bin/bash
# Quick setup script to create .env file

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}Slack Bot Environment Setup${NC}"
echo -e "${BLUE}================================${NC}\n"

# Create .env file if it doesn't exist
if [ -f ".env" ]; then
    echo -e "${YELLOW}⚠️  .env file already exists!${NC}"
    read -p "Do you want to overwrite it? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${BLUE}Keeping existing .env file${NC}"
        exit 0
    fi
fi

echo -e "${BLUE}Creating .env file...${NC}\n"

# Create .env with pre-configured Snowflake values
cat > .env << 'EOF'
# Slack Configuration - UPDATE THESE WITH YOUR TOKENS
SLACK_BOT_TOKEN=xoxb-your-bot-token-here
SLACK_APP_TOKEN=xapp-your-app-token-here

# Snowflake Configuration - Pre-configured from sql_executor_keypair
SNOWFLAKE_ACCOUNT=SFSENORTHAMERICA-DEMO_GFURIBONDO
SNOWFLAKE_USER=GFURIBONDO
SNOWFLAKE_WAREHOUSE=COMPUTE_WH
SNOWFLAKE_DATABASE=XR4TI
SNOWFLAKE_SCHEMA=PUBLIC
SNOWFLAKE_ROLE=ACCOUNTADMIN

# Key Pair Authentication
SNOWFLAKE_PRIVATE_KEY_PATH=/Users/gfuribondo/Cursor/SQLExecutor/.snowflake/rsa_key.p8
SNOWFLAKE_PRIVATE_KEY_PASSPHRASE=

# Snowflake Cortex Agent
SNOWFLAKE_CORTEX_AGENT=synthea_sv
EOF

echo -e "${GREEN}✓ .env file created!${NC}\n"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${YELLOW}NEXT STEPS:${NC}"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
echo -e "1. ${BLUE}Set up your Slack App:${NC}"
echo -e "   Follow the guide in: ${GREEN}SLACK_SETUP.md${NC}\n"
echo -e "2. ${BLUE}Get your Slack tokens:${NC}"
echo -e "   - Bot User OAuth Token (starts with xoxb-)"
echo -e "   - App-Level Token (starts with xapp-)\n"
echo -e "3. ${BLUE}Update .env file:${NC}"
echo -e "   ${GREEN}nano .env${NC}"
echo -e "   Replace the placeholder tokens with your actual tokens\n"
echo -e "4. ${BLUE}Start the bot:${NC}"
echo -e "   ${GREEN}./start_bot.sh${NC}\n"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

