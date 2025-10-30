import json
import logging
import os
from typing import Dict, List, Optional
from pathlib import Path
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
import snowflake.connector
from snowflake.connector import DictCursor

logger = logging.getLogger(__name__)


class SnowflakeCortexClient:
    """Client for interacting with Snowflake Cortex Agent"""
    
    def __init__(
        self,
        account: str,
        user: str,
        warehouse: str,
        database: str,
        schema: str,
        agent_name: str,
        password: Optional[str] = None,
        private_key_path: Optional[str] = None,
        private_key_passphrase: Optional[str] = None,
        pat_token: Optional[str] = None,
        role: Optional[str] = None
    ):
        """
        Initialize Snowflake Cortex client with multiple authentication options
        
        Args:
            account: Snowflake account identifier
            user: Snowflake username
            warehouse: Snowflake warehouse name
            database: Snowflake database name
            schema: Snowflake schema name
            agent_name: Name of the Cortex Agent
            password: Snowflake password (optional, for password auth)
            private_key_path: Path to private key file (for key pair auth)
            private_key_passphrase: Passphrase for encrypted private key
            pat_token: Personal Access Token (for PAT auth)
            role: Optional Snowflake role to use
        """
        self.account = account
        self.user = user
        self.password = password
        self.private_key_path = private_key_path
        self.private_key_passphrase = private_key_passphrase
        self.pat_token = pat_token
        self.warehouse = warehouse
        self.database = database
        self.schema = schema
        self.agent_name = agent_name
        self.role = role
        self.private_key = None
        
        # Load private key if provided
        if self.private_key_path:
            self._load_private_key()
        
        # Test connection on initialization
        self._test_connection()
    
    def _load_private_key(self):
        """Load and parse the private key file"""
        try:
            private_key_path = Path(self.private_key_path).expanduser()
            
            if not private_key_path.exists():
                raise FileNotFoundError(f"Private key file not found: {private_key_path}")
            
            with open(private_key_path, "rb") as key_file:
                private_key_data = key_file.read()
            
            # Parse the private key
            passphrase = None
            if self.private_key_passphrase:
                passphrase = self.private_key_passphrase.encode()
            
            self.private_key = serialization.load_pem_private_key(
                private_key_data,
                password=passphrase,
                backend=default_backend()
            )
            
            logger.info(f"Successfully loaded private key from {private_key_path}")
            
        except Exception as e:
            logger.error(f"Failed to load private key: {str(e)}")
            raise
        
    def _get_connection(self):
        """Create a new Snowflake connection"""
        connection_params = {
            'account': self.account,
            'user': self.user,
            'warehouse': self.warehouse,
            'database': self.database,
            'schema': self.schema
        }
        
        # Determine authentication method (priority: Key Pair > Password)
        # Note: PAT is NOT used for Snowflake connector, only for REST API calls
        if self.private_key:
            pkb = self.private_key.private_bytes(
                encoding=serialization.Encoding.DER,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
            connection_params['private_key'] = pkb
            logger.debug("Using key pair authentication for Snowflake connector")
        elif self.password:
            connection_params['password'] = self.password
            logger.debug("Using password authentication for Snowflake connector")
        else:
            raise ValueError("Either password or private_key_path must be provided for Snowflake connector")
        
        if self.role:
            connection_params['role'] = self.role
            
        return snowflake.connector.connect(**connection_params)
    
    def _test_connection(self):
        """Test the Snowflake connection"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT CURRENT_VERSION()")
            version = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            logger.info(f"Successfully connected to Snowflake (version: {version})")
        except Exception as e:
            logger.error(f"Failed to connect to Snowflake: {str(e)}")
            raise
    
    def chat(
        self,
        message: str,
        conversation_id: Optional[str] = None,
        history: Optional[List[Dict[str, str]]] = None
    ) -> Dict:
        """
        Send a message to the Cortex Agent using SQL
        
        Args:
            message: User message to send
            conversation_id: Optional conversation identifier
            history: Optional conversation history
            
        Returns:
            Dictionary with response message and metadata
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor(DictCursor)
            
            # Build conversation history for context
            conversation_context = []
            
            # Add conversation history if available
            if history and len(history) > 1:
                # Include recent conversation context (last 10 messages)
                for msg in history[-10:]:
                    conversation_context.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
            
            # Add current message
            conversation_context.append({
                "role": "user",
                "content": message
            })
            
            # Call Cortex Agent using REST API
            # Reference: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-run
            import requests
            import time
            import jwt
            import hashlib
            import base64
            from cryptography.hazmat.primitives import serialization
            
            # Generate JWT token with key pair authentication
            if not self.private_key:
                raise ValueError("Private key required for Cortex Agent REST API authentication")
            
            # Get public key fingerprint
            public_key_bytes = self.private_key.public_key().public_bytes(
                encoding=serialization.Encoding.DER,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            sha256_hash = hashlib.sha256(public_key_bytes).digest()
            public_key_fp = 'SHA256:' + base64.b64encode(sha256_hash).decode('utf-8')
            
            # Build qualified username using account locator (not org-account identifier)
            # For JWT, we need the account locator (e.g., IHB03430) not the org-account
            cursor.execute("SELECT CURRENT_ACCOUNT() AS ACCOUNT_LOCATOR")
            result = cursor.fetchone()
            account_locator = result['ACCOUNT_LOCATOR']
            qualified_username = f"{account_locator}.{self.user.upper()}"
            logger.debug(f"Using account locator: {account_locator} for JWT")
            
            # Convert account to hostname format
            account_host = self.account.lower().replace('_', '-')
            
            # Build JWT claims
            now = int(time.time())
            jwt_payload = {
                "iss": f"{qualified_username}.{public_key_fp}",
                "sub": qualified_username,
                "iat": now,
                "exp": now + 3600  # 1 hour expiration
            }
            
            # Sign JWT with private key
            private_key_pem = self.private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
            
            jwt_token = jwt.encode(jwt_payload, private_key_pem, algorithm="RS256")
            
            # Build the REST API endpoint
            agent_endpoint = f"https://{account_host}.snowflakecomputing.com/api/v2/databases/{self.database}/schemas/{self.schema}/agents/{self.agent_name}:run"
            
            # Prepare request payload
            request_payload = {
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": message
                            }
                        ]
                    }
                ]
            }
            
            # Set headers with JWT token
            headers = {
                "Authorization": f"Bearer {jwt_token}",
                "Content-Type": "application/json"
            }
            
            logger.info(f"Calling Cortex Agent REST API: {agent_endpoint}")
            logger.debug(f"Message: {message}")
            
            # Make REST API call
            response = requests.post(
                agent_endpoint,
                json=request_payload,
                headers=headers,
                timeout=120,
                stream=True  # For streaming responses
            )
            
            if response.status_code != 200:
                error_msg = f"Cortex Agent API error: {response.status_code} - {response.text}"
                logger.error(error_msg)
                raise Exception(error_msg)
            
            # Parse streaming response - only capture the LAST complete message
            response_texts = []  # Store all text segments
            final_message = None  # Store the complete final message
            current_event = None
            
            for line in response.iter_lines():
                if line:
                    line_str = line.decode('utf-8')
                    
                    # Track event type
                    if line_str.startswith('event: '):
                        current_event = line_str[7:].strip()
                    
                    # Parse data lines
                    elif line_str.startswith('data: '):
                        data_str = line_str[6:]  # Remove 'data: ' prefix
                        if data_str.strip() and data_str != '[DONE]':
                            try:
                                event_data = json.loads(data_str)
                                
                                # Skip thinking and status events - we only want the final answer
                                # Filter out: response.thinking.delta, response.status, response.tool_use, etc.
                                if current_event and ('thinking' in current_event or 
                                                     'status' in current_event or
                                                     'tool_use' in current_event or
                                                     'tool_result' in current_event):
                                    continue
                                
                                # Check for the final complete message (metadata event)
                                if current_event == 'metadata' and isinstance(event_data, dict):
                                    if 'message' in event_data:
                                        msg = event_data['message']
                                        if isinstance(msg, dict) and 'content' in msg:
                                            # This is the complete final message - store it
                                            final_message = msg
                                            continue
                                
                                # Only process response.text.delta events (the final answer)
                                if current_event == 'response.text.delta' and isinstance(event_data, dict):
                                    if 'text' in event_data:
                                        response_texts.append(event_data['text'])
                                    elif 'content' in event_data:
                                        content = event_data['content']
                                        if isinstance(content, str):
                                            response_texts.append(content)
                                        elif isinstance(content, list):
                                            for item in content:
                                                if isinstance(item, dict) and 'text' in item:
                                                    response_texts.append(item['text'])
                                                elif isinstance(item, str):
                                                    response_texts.append(item)
                            except json.JSONDecodeError as e:
                                continue
            
            # Build final response
            response_data = ""
            
            # Prefer the final complete message from metadata if available
            if final_message and 'content' in final_message:
                content = final_message['content']
                if isinstance(content, list):
                    for item in content:
                        if isinstance(item, dict) and item.get('type') == 'text' and 'text' in item:
                            response_data += item['text']
            
            # Otherwise use the accumulated text deltas
            if not response_data and response_texts:
                response_data = "".join(response_texts)
            
            logger.debug(f"Raw response ({len(response_data)} chars): {response_data[:200]}")
            
            # Use the accumulated response
            message_content = response_data if response_data else "No response from agent"
            
            cursor.close()
            conn.close()
            
            logger.info(f"Cortex Agent response received: {len(message_content)} characters")
            
            return {
                'message': message_content,
                'conversation_id': conversation_id,
                'metadata': {
                    'agent': self.agent_name
                }
            }
            
        except Exception as e:
            logger.error(f"Error querying Cortex Agent: {str(e)}", exc_info=True)
            
            # Provide a more helpful error message
            error_msg = str(e)
            if "Unknown function" in error_msg or "does not exist" in error_msg:
                return {
                    'message': f"I'm having trouble accessing the Cortex Agent '{self.agent_name}'. This could mean:\n\n"
                               f"• The agent doesn't exist or isn't accessible\n"
                               f"• You may need to check the agent name or permissions\n"
                               f"• Try asking your Snowflake admin about the '{self.agent_name}' agent\n\n"
                               f"Error: {error_msg}",
                    'conversation_id': conversation_id,
                    'metadata': {'error': error_msg}
                }
            raise
    
    def execute_query(self, query: str) -> List[Dict]:
        """
        Execute a SQL query directly on Snowflake
        
        Args:
            query: SQL query to execute
            
        Returns:
            List of result rows as dictionaries
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor(DictCursor)
            
            cursor.execute(query)
            results = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            return results
            
        except Exception as e:
            logger.error(f"Error executing query: {str(e)}", exc_info=True)
            raise
    
    def list_agents(self) -> List[str]:
        """
        List available Cortex Agents
        
        Returns:
            List of agent names
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Query to list available agents (adjust based on your setup)
            query = """
            SHOW CORTEX SEARCH SERVICES IN SCHEMA
            """
            
            cursor.execute(query)
            results = cursor.fetchall()
            
            agents = [row[1] for row in results]  # Assuming name is in second column
            
            cursor.close()
            conn.close()
            
            return agents
            
        except Exception as e:
            logger.warning(f"Could not list agents: {str(e)}")
            return []

