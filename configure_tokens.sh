#!/bin/bash
# Interactive script to configure Slack tokens for FuriBot

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║       FuriBot Token Configuration      ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}\n"

echo -e "${YELLOW}You need two tokens from your Slack App:${NC}"
echo -e "  1. Bot User OAuth Token (starts with ${GREEN}xoxb-${NC})"
echo -e "  2. App-Level Token (starts with ${GREEN}xapp-${NC})\n"

# Get Bot Token
echo -e "${BLUE}Enter your Bot User OAuth Token (xoxb-...):${NC}"
read -r BOT_TOKEN

# Get App Token
echo -e "\n${BLUE}Enter your App-Level Token (xapp-...):${NC}"
read -r APP_TOKEN

# Validate tokens
if [[ ! $BOT_TOKEN == xoxb-* ]]; then
    echo -e "\n${YELLOW}⚠️  Warning: Bot token should start with 'xoxb-'${NC}"
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

if [[ ! $APP_TOKEN == xapp-* ]]; then
    echo -e "\n${YELLOW}⚠️  Warning: App token should start with 'xapp-'${NC}"
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Update .env file
echo -e "\n${BLUE}Updating .env file...${NC}"

# Create temp file
temp_file=$(mktemp)

# Read and update .env
while IFS= read -r line; do
    if [[ $line == SLACK_BOT_TOKEN=* ]]; then
        echo "SLACK_BOT_TOKEN=$BOT_TOKEN" >> "$temp_file"
    elif [[ $line == SLACK_APP_TOKEN=* ]]; then
        echo "SLACK_APP_TOKEN=$APP_TOKEN" >> "$temp_file"
    else
        echo "$line" >> "$temp_file"
    fi
done < .env

# Replace original file
mv "$temp_file" .env

echo -e "${GREEN}✓ Tokens configured successfully!${NC}\n"

echo -e "${BLUE}Your configuration:${NC}"
echo -e "  Bot Token: ${GREEN}${BOT_TOKEN:0:20}...${NC}"
echo -e "  App Token: ${GREEN}${APP_TOKEN:0:20}...${NC}\n"

echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}Next step: Start FuriBot${NC}"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "\nRun: ${GREEN}./start_bot.sh${NC}\n"

