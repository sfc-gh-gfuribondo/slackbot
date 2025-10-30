-- Generate a Personal Access Token (PAT) for FuriBot
-- Run this in Snowsight as your user (GFURIBONDO)

-- 1. Switch to ACCOUNTADMIN role
USE ROLE ACCOUNTADMIN;

-- 2. Create Personal Access Token
-- This will generate a token that you can use for authentication
CREATE OR REPLACE SECURITY INTEGRATION furibot_pat
  TYPE = SNOWFLAKE
  ENABLED = TRUE;

-- 3. Generate the PAT (you'll get the token in the result)
-- Note: In Snowsight UI, go to your profile menu (top right) → 
-- "My Profile" → "Personal Access Tokens" → "Generate Token"
-- Give it a name like "FuriBot" and copy the token

-- Alternative: Use SQL to generate
-- Note: The token will only be shown once!
SELECT SYSTEM$GENERATE_PERSONAL_ACCESS_TOKEN('FURIBOT_TOKEN');

