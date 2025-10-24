#!/usr/bin/env python3
"""
Test the email extraction fix
"""

import re

def extract_email_from_message(message: str) -> str:
    """Extract email from user_details in message content"""
    try:
        # Look for <user_details><email>...</email></user_details> pattern
        email_match = re.search(r'<user_details><email>([^<]+)</email></user_details>', message)
        if email_match:
            return email_match.group(1).strip()
        
        # Fallback: look for any email pattern in the message
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, message)
        if email_match:
            return email_match.group(0)
        
        return ""
    except Exception as e:
        print(f"Error extracting email: {e}")
        return ""

def clean_story_text(message: str) -> str:
    """Remove metadata and extract just the story part"""
    try:
        # Remove everything from [Additional Context] onwards
        if '[Additional Context]' in message:
            story = message.split('[Additional Context]')[0].strip()
        else:
            story = message
        
        # Remove any remaining XML-like tags
        story = re.sub(r'<[^>]+>', '', story)
        return story.strip()
    except Exception as e:
        print(f"Error cleaning story: {e}")
        return message

# Test with the actual message from the logs
test_message = """ My last pizza story is kinda crazy, i was out with my gf and ordered a marghartia, and at the same time her ex bf also showed up to the pizza shop and started giving a weird look and ordered a marghrita as well., when they called for the order was ready, i and her ex bf went to collect the pizza and that guy gave me a push and i pushed him harder and both our pizzas fell down and the girl left the place in anger[Additional Context]
          <user_details><email>vrajashekar2022mscs@gmail.com</email></user_details>

<knowledge_graph>
       <twin_id>5df9786f-c6bc-440d-b0ad-a290b420aba1</twin_id>
       <results>
       {"total_nodes":0,"total_edges":0,"nodes":[],"edges":[]}
       </results>
</knowledge_graph>
          """

print("🧪 Testing Email Extraction Fix")
print("=" * 40)

# Test original message
print("📧 Original message email extraction:")
original_email = extract_email_from_message(test_message)
print(f"  Result: '{original_email}'")

# Test cleaned message
print("\n🧹 Cleaned message:")
cleaned_message = clean_story_text(test_message)
print(f"  Cleaned story: '{cleaned_message[:100]}...'")

print("\n📧 Cleaned message email extraction:")
cleaned_email = extract_email_from_message(cleaned_message)
print(f"  Result: '{cleaned_email}'")

print("\n✅ Summary:")
print(f"  Original message has email: {'✅ YES' if original_email else '❌ NO'}")
print(f"  Cleaned message has email: {'✅ YES' if cleaned_email else '❌ NO'}")
print(f"  Email found: {original_email}")

if original_email and not cleaned_email:
    print("\n🎯 ISSUE CONFIRMED: Email gets lost during message cleaning!")
    print("💡 SOLUTION: Pass original message to analytics, not cleaned message")
else:
    print("\n🤔 No issue found with email extraction")
