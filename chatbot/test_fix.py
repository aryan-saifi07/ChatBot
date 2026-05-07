import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from chatbot.language_utils import detect_topic_from_keywords
from chatbot.views import generate_cse_tutor_response, INTENT_RESPONSES

print("=" * 80)
print("TESTING TOPIC DETECTION & RESPONSE GENERATION")
print("=" * 80)

test_cases = [
    "explain software development life cycle",
    "what is sdlc",
    "agile methodology",
    "explain algorithm",
    "python programming",
    "bhai database kya hai",
]

for test in test_cases:
    print(f"\n📝 Input: '{test}'")
    topic = detect_topic_from_keywords(test)
    print(f"   Detected Topic: {topic}")
    
    response = generate_cse_tutor_response(test)
    print(f"   Response (first 100 chars): {response[:100]}...")
    
    # Check if it matches the expected intent
    if topic and topic in INTENT_RESPONSES:
        print(f"   ✅ Correct response for {topic}")
    else:
        print(f"   ⚠️  Topic detection may need improvement")
    print("-" * 80)
