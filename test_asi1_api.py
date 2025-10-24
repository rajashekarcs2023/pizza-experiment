#!/usr/bin/env python3
"""
ASI1 API Test Script
Diagnose issues with ASI1 API connectivity and authentication
"""

import os
import asyncio
import aiohttp
import requests
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

class ASI1Tester:
    def __init__(self):
        self.api_key = os.getenv("ASI_API_KEY", "not_found")
        self.base_url = "https://api.asi1.ai/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
    def print_config(self):
        print("🔧 ASI1 API Configuration:")
        print(f"  API Key: {self.api_key[:20]}...{self.api_key[-10:] if len(self.api_key) > 30 else self.api_key}")
        print(f"  Base URL: {self.base_url}")
        print(f"  Headers: {dict(self.headers)}")
        print()
    
    def test_sync_request(self):
        """Test synchronous API request"""
        print("🔄 Testing Synchronous Request...")
        
        url = f"{self.base_url}/chat/completions"
        payload = {
            "messages": [{"role": "user", "content": "Hello, can you respond with just 'API working'?"}],
            "model": "asi1-mini"
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload, timeout=10)
            print(f"  Status Code: {response.status_code}")
            print(f"  Response Headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"  ✅ Success! Response: {data.get('choices', [{}])[0].get('message', {}).get('content', 'No content')}")
                return True
            else:
                print(f"  ❌ Error Response: {response.text}")
                return False
                
        except requests.exceptions.Timeout:
            print("  ❌ Request timed out")
            return False
        except requests.exceptions.ConnectionError:
            print("  ❌ Connection error - check internet/URL")
            return False
        except Exception as e:
            print(f"  ❌ Unexpected error: {e}")
            return False
    
    async def test_async_request(self):
        """Test asynchronous API request"""
        print("🔄 Testing Asynchronous Request...")
        
        url = f"{self.base_url}/chat/completions"
        payload = {
            "messages": [{"role": "user", "content": "Hello, can you respond with just 'ASYNC API working'?"}],
            "model": "asi1-mini"
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=self.headers, json=payload) as response:
                    print(f"  Status Code: {response.status}")
                    print(f"  Response Headers: {dict(response.headers)}")
                    
                    if response.status == 200:
                        data = await response.json()
                        content = data.get('choices', [{}])[0].get('message', {}).get('content', 'No content')
                        print(f"  ✅ Success! Response: {content}")
                        return True
                    else:
                        error_text = await response.text()
                        print(f"  ❌ Error Response: {error_text}")
                        return False
                        
        except asyncio.TimeoutError:
            print("  ❌ Request timed out")
            return False
        except aiohttp.ClientError as e:
            print(f"  ❌ Client error: {e}")
            return False
        except Exception as e:
            print(f"  ❌ Unexpected error: {e}")
            return False
    
    def test_pizza_story_evaluation(self):
        """Test the actual pizza story evaluation"""
        print("🍕 Testing Pizza Story Evaluation...")
        
        test_story = "I once ate pizza in Italy and it was amazing! The cheese was perfect and the crust was like heaven."
        
        prompt = f"""
        You are a fun pizza story evaluator for a conference coupon system. 
        Rate this pizza story on a scale of 1-10 based on:
        - Creativity and originality (40%)
        - Pizza relevance and enthusiasm (30%) 
        - Storytelling quality and engagement (20%)
        - Length and effort (10%)

        Story to evaluate: "{test_story}"

        Respond with ONLY a JSON object like this:
        {{"rating": 7, "explanation": "Great story with good details about the pizza experience. Shows real enthusiasm and has some creative elements."}}
        
        Be generous but fair - this is meant to be fun!
        """
        
        url = f"{self.base_url}/chat/completions"
        payload = {
            "messages": [{"role": "user", "content": prompt}],
            "model": "asi1-mini"
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload, timeout=15)
            print(f"  Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '')
                print(f"  Raw Response: {content}")
                
                # Try to parse JSON
                import re
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    try:
                        result = json.loads(json_match.group())
                        rating = result.get('rating', 'N/A')
                        explanation = result.get('explanation', 'N/A')
                        print(f"  ✅ Parsed Rating: {rating}/10")
                        print(f"  ✅ Explanation: {explanation}")
                        return True
                    except json.JSONDecodeError:
                        print("  ⚠️ Could not parse JSON from response")
                        return False
                else:
                    print("  ⚠️ No JSON found in response")
                    return False
            else:
                print(f"  ❌ Error: {response.text}")
                return False
                
        except Exception as e:
            print(f"  ❌ Error: {e}")
            return False
    
    def test_different_endpoints(self):
        """Test different potential endpoints"""
        print("🔍 Testing Different Endpoints...")
        
        endpoints_to_test = [
            "https://api.asi1.ai/v1/chat/completions",
            "https://asi1.ai/api/v1/chat/completions", 
            "https://api.asi1.ai/chat/completions",
            "https://asi1-api.com/v1/chat/completions"
        ]
        
        simple_payload = {
            "messages": [{"role": "user", "content": "test"}],
            "model": "asi1-mini"
        }
        
        for endpoint in endpoints_to_test:
            print(f"  Testing: {endpoint}")
            try:
                response = requests.post(endpoint, headers=self.headers, json=simple_payload, timeout=5)
                print(f"    Status: {response.status_code}")
                if response.status_code != 404:
                    print(f"    Response: {response.text[:100]}...")
            except Exception as e:
                print(f"    Error: {e}")
        print()

def main():
    print("🧪 ASI1 API Diagnostic Test")
    print("=" * 50)
    
    tester = ASI1Tester()
    tester.print_config()
    
    # Test 1: Basic sync request
    sync_success = tester.test_sync_request()
    print()
    
    # Test 2: Basic async request
    async_success = asyncio.run(tester.test_async_request())
    print()
    
    # Test 3: Pizza story evaluation
    if sync_success or async_success:
        pizza_success = tester.test_pizza_story_evaluation()
        print()
    
    # Test 4: Different endpoints
    tester.test_different_endpoints()
    
    # Summary
    print("📋 Test Summary:")
    print(f"  Sync Request: {'✅ PASS' if sync_success else '❌ FAIL'}")
    print(f"  Async Request: {'✅ PASS' if async_success else '❌ FAIL'}")
    
    if not sync_success and not async_success:
        print("\n🚨 Diagnosis:")
        print("  - API key might be invalid or expired")
        print("  - Base URL might be incorrect")
        print("  - ASI1 service might be down")
        print("  - Network connectivity issues")
        print("\n💡 Recommendations:")
        print("  1. Verify API key with ASI1 support")
        print("  2. Check ASI1 documentation for correct endpoint")
        print("  3. Try setting USE_AI_EVALUATION = False in config.py")

if __name__ == "__main__":
    main()
