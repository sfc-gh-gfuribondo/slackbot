# 🔑 Generate Personal Access Token (PAT) for FuriBot

## Method 1: Using Snowsight UI (Easiest!)

1. **Open Snowsight**: Go to https://app.snowflake.com
2. **Click your profile** (top right corner with your name/initials)
3. **Select "My Profile"**
4. **Click "Personal Access Tokens"** tab
5. **Click "+ Token"** button
6. Fill in:
   - **Token Name**: `FuriBot`
   - **Token Lifetime**: Choose a duration (e.g., 90 days, 1 year)
7. **Click "Generate Token"**
8. **COPY THE TOKEN IMMEDIATELY** - it will only be shown once!
   - It will look like: `sfp-abcd1234efgh5678...`

---

## Method 2: Using SQL

Run this in a Snowsight SQL worksheet:

```sql
-- Use ACCOUNTADMIN role
USE ROLE ACCOUNTADMIN;

-- Generate Personal Access Token
-- The token will be displayed in the results
SELECT SYSTEM$GENERATE_PERSONAL_ACCESS_TOKEN('FURIBOT_TOKEN') AS PAT_TOKEN;
```

**Copy the token from the result!**

---

## ⚠️ Important Notes

- **Save the token immediately** - you can only see it once
- The token starts with `sfp-`
- Keep it secure like a password
- You can revoke it anytime in "My Profile" → "Personal Access Tokens"

---

## 🔐 Add PAT to FuriBot Configuration

Once you have your PAT token, run this command:

```bash
cd /Users/gfuribondo/Cursor/slackbot

# Update .env with your PAT
# Replace YOUR_PAT_TOKEN_HERE with your actual token
cat >> .env << 'EOF'

# Personal Access Token (recommended)
SNOWFLAKE_PAT=YOUR_PAT_TOKEN_HERE
EOF
```

Or manually edit `.env`:

```bash
nano .env
```

Add this line at the top:
```bash
SNOWFLAKE_PAT=sfp-your-actual-token-here
```

---

## ✅ Benefits of Using PAT

- ✓ Easier than managing private keys
- ✓ Can be revoked anytime without affecting other connections
- ✓ Time-limited for better security
- ✓ Works well with Cortex Agents
- ✓ Simple to rotate when expired

---

## 🧪 Test Connection with PAT

After adding your PAT, test the connection:

```bash
cd /Users/gfuribondo/Cursor/slackbot
source venv/bin/activate
python3 test_connection.py
```

You should see:
```
✓ Successfully connected to Snowflake!
✓ Using Personal Access Token (PAT) authentication
```

---

## 🚀 Restart FuriBot

Once PAT is configured:

```bash
# Stop current bot
pkill -f "python3 app.py"

# Start with PAT
cd /Users/gfuribondo/Cursor/slackbot
./start_bot.sh
```

---

## 🔄 When PAT Expires

When your PAT expires, just:
1. Generate a new one (same steps above)
2. Update `.env` with the new token
3. Restart FuriBot

---

**Need help?** Just let me know and I'll guide you through it!

