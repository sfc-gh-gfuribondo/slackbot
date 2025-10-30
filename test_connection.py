#!/usr/bin/env python3
"""Test Snowflake connection with key pair authentication"""

import sys
from pathlib import Path
from snowflake_cortex import SnowflakeCortexClient

def test_connection():
    """Test connection to Snowflake"""
    print("Testing Snowflake connection...")
    print("-" * 50)
    
    # Configuration from sql_executor_keypair
    config = {
        'account': 'SFSENORTHAMERICA-DEMO_GFURIBONDO',
        'user': 'GFURIBONDO',
        'warehouse': 'COMPUTE_WH',
        'database': 'XR4TI',
        'schema': 'PUBLIC',
        'agent_name': 'synthea_sv',
        'private_key_path': '/Users/gfuribondo/Cursor/SQLExecutor/.snowflake/rsa_key.p8',
        'role': 'ACCOUNTADMIN'
    }
    
    print(f"Account: {config['account']}")
    print(f"User: {config['user']}")
    print(f"Database: {config['database']}")
    print(f"Schema: {config['schema']}")
    print(f"Warehouse: {config['warehouse']}")
    print(f"Role: {config['role']}")
    print(f"Private Key: {config['private_key_path']}")
    print(f"Agent: {config['agent_name']}")
    print("-" * 50)
    
    # Check if private key exists
    key_path = Path(config['private_key_path'])
    if not key_path.exists():
        print(f"❌ ERROR: Private key file not found at {key_path}")
        return False
    else:
        print(f"✓ Private key file found")
    
    try:
        # Initialize client
        print("\nInitializing Snowflake Cortex client...")
        client = SnowflakeCortexClient(**config)
        
        print("✓ Successfully connected to Snowflake!")
        print("-" * 50)
        
        # Test a simple query
        print("\nTesting query execution...")
        result = client.execute_query("SELECT CURRENT_USER(), CURRENT_ROLE(), CURRENT_DATABASE(), CURRENT_SCHEMA()")
        
        print("Query results:")
        for row in result:
            print(f"  User: {row.get('CURRENT_USER()', 'N/A')}")
            print(f"  Role: {row.get('CURRENT_ROLE()', 'N/A')}")
            print(f"  Database: {row.get('CURRENT_DATABASE()', 'N/A')}")
            print(f"  Schema: {row.get('CURRENT_SCHEMA()', 'N/A')}")
        
        print("-" * 50)
        print("✅ Connection test PASSED!")
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)

