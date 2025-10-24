#!/usr/bin/env python3
"""
Test if agent can access environment variables
"""

import os
from dotenv import load_dotenv

# Test 1: Direct import
print("🔧 Testing Environment Variable Access:")
print("=" * 40)

# Load dotenv
load_dotenv()

# Check API key
api_key = os.getenv("ASI_API_KEY", "NOT_FOUND")
print(f"Direct access: {api_key[:20]}...{api_key[-10:] if len(api_key) > 30 else api_key}")

# Test 2: Import ai_functions and check
print("\n🤖 Testing AI Functions Import:")
try:
    from ai_functions import ASI1_API_KEY, asi1_client
    print(f"AI Functions API Key: {ASI1_API_KEY[:20]}...{ASI1_API_KEY[-10:] if len(ASI1_API_KEY) > 30 else ASI1_API_KEY}")
    print(f"ASI1 Client initialized: {asi1_client is not None}")
except Exception as e:
    print(f"Error importing AI functions: {e}")

# Test 3: Quick API test
print("\n🧪 Quick API Test:")
try:
    import asyncio
    from ai_functions import ai_evaluate_story
    
    async def test_story():
        try:
            rating, explanation = await ai_evaluate_story("I love pizza so much!")
            print(f"✅ Story evaluation works: {rating}/10 - {explanation}")
            return True
        except Exception as e:
            print(f"❌ Story evaluation failed: {e}")
            return False
    
    success = asyncio.run(test_story())
    
except Exception as e:
    print(f"❌ Could not test story evaluation: {e}")

print("\n✅ Environment test complete!")
