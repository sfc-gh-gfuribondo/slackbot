# 🧠 Snowflake Cortex Agent Setup Guide

Based on the official Snowflake Quickstart: [Integrate Snowflake Cortex Agents with Slack](https://quickstarts.snowflake.com/guide/integrate_snowflake_cortex_agents_with_slack/index.html)

This guide will help you set up your Cortex Agent in Snowflake Intelligence.

---

## Prerequisites

- ✅ Snowflake account in a supported region
- ✅ ACCOUNTADMIN or equivalent role
- ✅ Your Cortex Agent `synthea_sv` should already exist

---

## What is a Cortex Agent?

A **Cortex Agent** is an intelligent entity within Snowflake Intelligence that acts on behalf of users. Agents can:
- Answer natural language questions about your data
- Use tools like Cortex Analyst (for SQL generation) and Cortex Search (for document search)
- Orchestrate multi-step tasks
- Provide contextual, conversational responses

---

## Check Your Existing Agent

Your agent `synthea_sv` should already be configured. Let's verify:

### Step 1: View Your Agent in Snowsight

1. Open Snowsight (https://app.snowflake.com)
2. In the left navigation menu, select **AI & ML** → **Agents**
3. Look for your agent: **synthea_sv**

### Step 2: Verify Agent Configuration

```sql
-- Switch to the appropriate role
USE ROLE ACCOUNTADMIN;

-- Check if agent exists
SHOW AGENTS IN ACCOUNT;

-- Describe your agent
DESC AGENT synthea_sv;
```

---

## Agent Configuration for Slack Bot

For the Slack bot to work properly, your agent needs to be accessible via REST API.

### Required Information

You'll need these details for your `.env` file:

```bash
# From your Snowflake connection
SNOWFLAKE_ACCOUNT=SFSENORTHAMERICA-DEMO_GFURIBONDO
SNOWFLAKE_DATABASE=XR4TI
SNOWFLAKE_SCHEMA=PUBLIC  # Or the schema where synthea_sv is located

# Agent name
SNOWFLAKE_CORTEX_AGENT=synthea_sv
```

### Agent REST API Endpoint Format

The bot will construct this endpoint automatically:
```
https://<account>.snowflakecomputing.com/api/v2/databases/<database>/schemas/<schema>/agents/<agent_name>:run
```

For your setup:
```
https://SFSENORTHAMERICA-DEMO_GFURIBONDO.snowflakecomputing.com/api/v2/databases/XR4TI/schemas/PUBLIC/agents/synthea_sv:run
```

---

## Verify Agent Schema Location

Run this to find where your agent is located:

```sql
-- Find the agent's schema
SHOW AGENTS LIKE 'synthea_sv';

-- This will show you the database and schema where synthea_sv is located
```

Update your `.env` file with the correct database and schema.

---

## Test Agent via SQL (Optional)

You can test your agent directly in Snowsight:

```sql
-- Use the appropriate role
USE ROLE ACCOUNTADMIN;

-- Set your warehouse
USE WAREHOUSE COMPUTE_WH;

-- Test the agent (if it supports SQL interface)
SELECT SNOWFLAKE.CORTEX_AGENT.RUN(
    'synthea_sv',
    'What patient data is available?'
) AS response;
```

---

## Agent Tools and Capabilities

Cortex Agents can use various tools:

### 1. **Cortex Analyst** (SQL Generation)
- Converts natural language to SQL
- Queries structured data in tables
- Returns data-driven answers

### 2. **Cortex Search Services** (Document Search)
- Searches through unstructured documents
- Retrieves relevant information from PDFs, docs, etc.

### 3. **Custom Instructions**
- Define agent behavior
- Set sample questions
- Configure response style

---

## Common Agent Configuration

If you need to create or modify an agent, here's the typical setup:

### 1. Create Agent in Snowsight

1. Go to **AI & ML** → **Agents**
2. Click **Create agent**
3. Fill in:
   - **Schema**: `<database>.<schema>` (e.g., `XR4TI.PUBLIC`)
   - **Agent object name**: `synthea_sv`
   - **Display name**: `Synthea Assistant`

### 2. Add Instructions

```
This agent helps users query and analyze Synthea synthetic health data.
It can answer questions about patient demographics, conditions, treatments, and more.
```

### 3. Add Sample Questions

```
- What patient data is available?
- Show me patient demographics
- What are the most common conditions?
- Analyze patient age distribution
```

### 4. Configure Tools

**If using Cortex Analyst:**
- Add semantic model for your data tables
- Specify warehouse for query execution
- Set query timeout

**If using Cortex Search:**
- Add search service
- Configure ID and title columns

---

## Troubleshooting Agent Access

### Issue: "Agent not found"

```sql
-- Check agent exists and you have access
SHOW AGENTS IN ACCOUNT;

-- Grant access if needed
GRANT USAGE ON AGENT synthea_sv TO ROLE ACCOUNTADMIN;
```

### Issue: "Permission denied"

```sql
-- Grant necessary privileges
GRANT ALL ON AGENT synthea_sv TO ROLE ACCOUNTADMIN;

-- Or grant to your specific role
GRANT ALL ON AGENT synthea_sv TO ROLE <your_role>;
```

### Issue: "REST API returns 404"

- Verify the database and schema in your `.env` file
- Check that the agent name is spelled correctly
- Ensure your account identifier is correct

```sql
-- Get your account identifier
SELECT CURRENT_ACCOUNT();
SELECT CURRENT_REGION();
```

---

## Update .env for Agent

Make sure your `.env` file has the correct values:

```bash
# Snowflake Configuration
SNOWFLAKE_ACCOUNT=SFSENORTHAMERICA-DEMO_GFURIBONDO
SNOWFLAKE_USER=GFURIBONDO
SNOWFLAKE_WAREHOUSE=COMPUTE_WH
SNOWFLAKE_ROLE=ACCOUNTADMIN

# Agent Configuration - UPDATE THESE IF NEEDED
SNOWFLAKE_DATABASE=XR4TI
SNOWFLAKE_SCHEMA=PUBLIC  # Change if agent is in different schema
SNOWFLAKE_CORTEX_AGENT=synthea_sv

# Key Pair Auth
SNOWFLAKE_PRIVATE_KEY_PATH=/Users/gfuribondo/Cursor/SQLExecutor/.snowflake/rsa_key.p8
SNOWFLAKE_PRIVATE_KEY_PASSPHRASE=
```

---

## Testing the Agent Connection

After setting up, test the agent:

```bash
# Run the connection test
source venv/bin/activate
python3 test_connection.py
```

If successful, you should see:
```
✓ Successfully connected to Snowflake!
✓ Cortex Agent 'synthea_sv' is accessible
```

---

## Agent Best Practices

1. **Clear Instructions**: Define what the agent should and shouldn't do
2. **Sample Questions**: Provide examples to guide users
3. **Tool Configuration**: Ensure tools have proper access to data
4. **Security**: Grant access only to necessary roles
5. **Testing**: Test queries before deploying to Slack

---

## Next Steps

Once your agent is configured:

1. ✅ Verify agent exists and is accessible
2. ✅ Update `.env` with correct database/schema
3. ✅ Test connection: `python3 test_connection.py`
4. ✅ Set up Slack app (see `CREATE_SLACK_APP.md`)
5. ✅ Start the bot: `./start_bot.sh`

---

## Resources

- 📚 [Official Snowflake Quickstart Guide](https://quickstarts.snowflake.com/guide/integrate_snowflake_cortex_agents_with_slack/)
- 📖 [Cortex Agents Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agent)
- 🔍 [Cortex Analyst Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst)
- 🔎 [Cortex Search Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-search)

---

## Questions About Your Agent?

Run these queries in Snowsight:

```sql
-- View all agents you have access to
SHOW AGENTS;

-- Get detailed info about synthea_sv
DESC AGENT synthea_sv;

-- Check your current role and permissions
SELECT CURRENT_ROLE(), CURRENT_USER(), CURRENT_WAREHOUSE();

-- Test a simple query
SELECT CURRENT_VERSION();
```

---

**Your agent setup should now be complete!** 🎉

Proceed to set up your Slack app using `CREATE_SLACK_APP.md`.

