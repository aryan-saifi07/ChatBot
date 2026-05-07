import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from chatbot.language_utils import detect_topic_from_keywords
from chatbot.prompts import CSE_TOPICS

print("=" * 80)
print("TESTING KEYWORD DETECTION FOR TOPIC IDENTIFICATION")
print("=" * 80)

test_cases = [
    "explain software development life cycle",
    "what is sdlc",
    "agile methodology",
    "explain algorithm",
    "python programming",
    "database query",
]

print("\n✅ CHECKING IF KEYWORDS ARE PROPERLY MAPPED:\n")

for test in test_cases:
    print(f"📝 Input: '{test}'")
    topic = detect_topic_from_keywords(test)
    
    if topic:
        print(f"   ✅ Detected Topic: {topic}")
        keywords = CSE_TOPICS.get(topic, [])
        for keyword in keywords:
            if keyword in test.lower():
                print(f"      → Matched keyword: '{keyword}'")
    else:
        print(f"   ⚠️  No topic detected - checking for partial matches:")
        for topic_name, keywords in CSE_TOPICS.items():
            for keyword in keywords:
                if keyword in test.lower():
                    print(f"      → Should have matched '{keyword}' in '{topic_name}'")
    print()

print("=" * 80)
print("SOFTWARE ENGINEERING KEYWORDS:")
print(CSE_TOPICS.get("software_engineering", []))
