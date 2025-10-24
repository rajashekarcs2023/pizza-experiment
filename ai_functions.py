# ai_functions.py
"""
AI-powered functions using asi1 API instead of static pattern matching
"""

import requests
import json
from typing import Dict, Tuple, Optional
import asyncio
import aiohttp
from datetime import datetime

class ASI1Client:
    """Client for asi1 AI API"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.asi1.ai/v1"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    async def chat_completion(self, messages: list, model: str = "asi1-mini") -> Optional[str]:
        """Make async chat completion request"""
        url = f"{self.base_url}/chat/completions"
        payload = {
            "messages": messages,
            "model": model
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=self.headers, json=payload) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data['choices'][0]['message']['content']
                    else:
                        print(f"API Error: {response.status}")
                        return None
        except Exception as e:
            print(f"ASI1 API Error: {e}")
            return None
    
    def sync_chat_completion(self, messages: list, model: str = "asi1-mini") -> Optional[str]:
        """Synchronous chat completion for testing"""
        url = f"{self.base_url}/chat/completions"
        payload = {
            "messages": messages,
            "model": model
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload, timeout=10)
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            else:
                print(f"API Error: {response.status_code}")
                return None
        except Exception as e:
            print(f"ASI1 API Error: {e}")
            return None

# Initialize ASI1 client (API key from environment or config)
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

ASI1_API_KEY = os.getenv("ASI_API_KEY", "your_api_key_here")
asi1_client = ASI1Client(ASI1_API_KEY)

async def ai_evaluate_story(story: str) -> Tuple[int, str]:
    """
    AI-powered story evaluation using asi1 API
    Returns: (rating_1_to_10, explanation)
    """
    
    prompt = f"""
    You are a fun pizza story evaluator for a conference coupon system. 
    Rate this pizza story on a scale of 1-10 based on:
    - Creativity and originality (40%)
    - Pizza relevance and enthusiasm (30%) 
    - Storytelling quality and engagement (20%)
    - Length and effort (10%)

    Story to evaluate: "{story}"

    Respond with ONLY a JSON object like this:
    {{"rating": 7, "explanation": "Great story with good details about the pizza experience. Shows real enthusiasm and has some creative elements."}}
    
    Be generous but fair - this is meant to be fun! Stories about pizza adventures, weird toppings, memorable moments, or food disasters all deserve good ratings if they show effort.
    """
    
    messages = [{"role": "user", "content": prompt}]
    
    try:
        response = await asi1_client.chat_completion(messages)
        if response:
            # Try to parse JSON response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                rating = min(10, max(1, int(result.get('rating', 5))))
                explanation = result.get('explanation', 'AI evaluation completed')
                return rating, explanation
        
        # Fallback to rule-based if AI fails
        from functions import evaluate_story_quality
        fallback_rating = evaluate_story_quality(story)
        return fallback_rating, "Used fallback evaluation (AI unavailable)"
        
    except Exception as e:
        print(f"AI evaluation error: {e}")
        from functions import evaluate_story_quality
        fallback_rating = evaluate_story_quality(story)
        return fallback_rating, "Used fallback evaluation (AI error)"

async def ai_generate_personalized_response(story: str, rating: int, tier: str, coupon_code: str) -> str:
    """
    Generate personalized response based on user's story using AI
    """
    
    prompt = f"""
    You are a fun, enthusiastic pizza agent at a tech conference. A user just shared this pizza story and earned a {tier} tier coupon.

    User's story: "{story}"
    Story rating: {rating}/10
    Coupon code: {coupon_code}
    Coupon tier: {tier}

    Write a personalized, encouraging response that:
    1. Acknowledges something specific from their story
    2. Shows enthusiasm appropriate to their rating
    3. Clearly presents their coupon code
    4. Explains what pizza they get
    5. Keeps it fun and pizza-themed (use emojis!)

    Make it feel personal and genuine, not generic. 2-4 sentences max.
    """
    
    messages = [{"role": "user", "content": prompt}]
    
    try:
        response = await asi1_client.chat_completion(messages)
        if response:
            return response.strip()
    except Exception as e:
        print(f"AI response generation error: {e}")
    
    # Fallback to static response
    tier_messages = {
        "PREMIUM": f"🎉 Amazing story! Your coupon: **{coupon_code}** - Gets you a LARGE premium pizza! 🏆",
        "STANDARD": f"😊 Great story! Your coupon: **{coupon_code}** - Gets you a MEDIUM pizza! 👍", 
        "BASIC": f"🍕 Thanks for sharing! Your coupon: **{coupon_code}** - Gets you a tasty pizza! 🙂"
    }
    return tier_messages.get(tier, f"Your coupon: {coupon_code}")

async def ai_detect_spam_or_abuse(message: str, user_history: list = None) -> Tuple[bool, str]:
    """
    AI-powered spam and abuse detection
    Returns: (is_suspicious, reason)
    """
    
    # Build context
    history_context = ""
    if user_history:
        recent_messages = user_history[-3:]  # Last 3 messages
        history_context = f"User's recent messages: {recent_messages}"
    
    prompt = f"""
    You are a content moderator for a fun pizza coupon system at a tech conference.
    
    Analyze this message for:
    - Spam or bot-like behavior
    - Inappropriate content 
    - Attempts to game the system
    - Non-pizza related requests that seem malicious
    
    Message: "{message}"
    {history_context}
    
    Respond with JSON only:
    {{"suspicious": false, "reason": "Message appears genuine and appropriate"}}
    
    Be lenient - this is a fun conference activity. Only flag obvious spam, abuse, or system gaming attempts.
    """
    
    messages = [{"role": "user", "content": prompt}]
    
    try:
        response = await asi1_client.chat_completion(messages)
        if response:
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result.get('suspicious', False), result.get('reason', 'AI analysis')
    except Exception as e:
        print(f"AI moderation error: {e}")
    
    # Fallback - basic check
    message_lower = message.lower()
    spam_indicators = ['buy now', 'click here', 'free money', 'http://', 'https://']
    
    for indicator in spam_indicators:
        if indicator in message_lower:
            return True, f"Contains spam indicator: {indicator}"
    
    return False, "Passed basic checks"

async def ai_understand_user_intent(message: str) -> Dict[str, any]:
    """
    Understand what the user wants using AI instead of keyword matching
    """
    
    prompt = f"""
    Analyze this message to understand what the user wants from a pizza coupon agent.
    
    Message: "{message}"
    
    Classify the intent and respond with JSON only:
    {{
        "intent": "request_pizza|ask_question|complaint|greeting|story_sharing|other",
        "wants_coupon": true/false,
        "topic": "brief description",
        "confidence": 0.95
    }}
    
    Intents:
    - request_pizza: Wants a pizza coupon
    - ask_question: Asking about how it works
    - complaint: Unhappy with something
    - greeting: Just saying hi
    - story_sharing: Telling a story (might be response to prompt)
    - other: Something else
    """
    
    messages = [{"role": "user", "content": prompt}]
    
    try:
        response = await asi1_client.chat_completion(messages)
        if response:
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
    except Exception as e:
        print(f"AI intent analysis error: {e}")
    
    # Fallback - keyword matching
    message_lower = message.lower()
    pizza_keywords = ['pizza', 'coupon', 'hungry', 'food', 'eat']
    
    if any(keyword in message_lower for keyword in pizza_keywords):
        return {
            "intent": "request_pizza",
            "wants_coupon": True,
            "topic": "pizza request",
            "confidence": 0.7
        }
    
    return {
        "intent": "other",
        "wants_coupon": False,
        "topic": "unclear",
        "confidence": 0.5
    }

async def ai_generate_dynamic_prompts() -> str:
    """
    Generate variety in story prompts using AI for CalHacks
    """
    
    prompt = """
    Generate a fun, engaging prompt asking CalHacks hackers to share a pizza story for a coupon.
    
    Context: This is for CalHacks hackathon, where university students from across the country are building 
    amazing projects. Fetch.ai is the main sponsor/co-host providing pizza.
    
    Make it creative and different from typical prompts. Include:
    - Fun personality/theme (pizza genie, pizza detective, pizza time traveler, etc.)
    - Acknowledge they're brilliant hackers working hard
    - Mention Fetch.ai sponsoring/providing pizza
    - Reference hackathon vibes (coding, all-nighters, innovation)
    - Mention that better stories get better coupons
    - Use emojis and make it engaging
    - Keep it 3-4 sentences max
    
    Be creative with themes like: pizza time travel, pizza superhero, pizza scientist, hackathon pizza oracle, etc.
    """
    
    messages = [{"role": "user", "content": prompt}]
    
    try:
        response = await asi1_client.chat_completion(messages)
        if response:
            return response.strip()
    except Exception as e:
        print(f"AI prompt generation error: {e}")
    
    # Fallback with CalHacks theme
    import random
    fallback_prompts = [
        "🍕 Hey CalHacks hacker! Welcome to Fetch.ai's Pizza Paradise! ✨\n\nYou're crushing code, building amazing projects, and bringing innovation from universities across the country - you definitely deserve pizza! 🎓\n\nBut first, I need to hear your most epic pizza story! Tell me about:\n• Your craziest late-night coding pizza session\n• Your dream hackathon fuel (aka pizza combo)\n• A time pizza saved your project\n• Or any pizza-related tale!\n\nThe more creative and fun your story, the better your coupon! Fetch.ai is here to fuel your innovation! 🎭🚀",
        "🍕 Greetings, CalHacks innovator! I'm the Pizza Genie! 🧞‍♂️\n\nFetch.ai sees you grinding away at this hackathon, bringing brilliant ideas from campuses nationwide! You've earned a pizza break! 🎓✨\n\nTo unlock your pizza treasures, complete the ancient ritual of... STORYTELLING! 📚\n\nShare your most legendary pizza tale:\n• The weirdest topping combo during an all-nighter\n• Your best pizza-fueled hackathon memory\n• Why hackers like you deserve free pizza\n• A pizza moment that kept you going\n\nMake it interesting - boring stories get basic coupons! 😉🚀",
        "🍕 Pizza patrol reporting for CalHacks duty! 🚔\n\nFetch.ai has detected elevated hunger levels among brilliant hackers from universities across the nation! You're building the future - time to fuel up! 🎓⚡\n\nBefore I issue your emergency pizza coupon, I need your pizza credentials:\n\nTell me a story about:\n• How pizza powers your coding sessions\n• The most memorable hackathon pizza moment\n• A pizza story worth sharing with fellow hackers\n• Why pizza makes innovation possible\n\nThe CalHacks Pizza Council (powered by Fetch.ai) will review your application! 📋✨🚀"
    ]
    return random.choice(fallback_prompts)

# Testing functions
def test_ai_functions():
    """Test AI functions synchronously"""
    
    # Test story evaluation
    test_story = "I once ate pizza in Italy and it changed my life! The cheese was perfect and the crust was like heaven. I'll never forget that moment."
    
    # Note: This would need to be run in async context in real usage
    print("Testing AI functions...")
    print("Note: These require async context in real usage")
    
    # Test sync version for demonstration
    messages = [{"role": "user", "content": f"Rate this pizza story 1-10: {test_story}"}]
    response = asi1_client.sync_chat_completion(messages)
    print(f"AI Response: {response}")

if __name__ == "__main__":
    test_ai_functions()