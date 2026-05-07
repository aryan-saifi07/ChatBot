#!/usr/bin/env python
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from chatbot.language_utils import detect_topic_from_keywords
from chatbot.prompts import CSE_TOPICS

print("=" * 90)
print("FINAL VERIFICATION - TOPIC DETECTION FIX")
print("=" * 90)

test_cases = [
    ("explain software development life cycle", "software_engineering"),
    ("sdlc phases", "software_engineering"),
    ("agile vs waterfall", "software_engineering"),
    ("code review process", "software_engineering"),
    ("explain ai", "ai_ml"),
    ("machine learning basics", "ai_ml"),
    ("python loops", "python"),
    ("what is recursion", "dsa"),
    ("explain database", "dbms"),
    ("network protocol", "networks"),
]

passed = 0
failed = 0

print("\nTesting Topic Detection with Word Boundaries:\n")

for user_input, expected_topic in test_cases:
    detected = detect_topic_from_keywords(user_input)
    status = "✅" if detected == expected_topic else "❌"
    
    if detected == expected_topic:
        passed += 1
    else:
        failed += 1
    
    print(f"{status} Input: '{user_input}'")
    print(f"   Expected: {expected_topic} | Got: {detected}")
    
    if detected != expected_topic:
        print(f"   ⚠️  MISMATCH!")
    print()

print("=" * 90)
print(f"RESULTS: {passed} passed ✅ | {failed} failed ❌")
print("=" * 90)

if failed == 0:
    print("\n🎉 ALL TESTS PASSED! Topic detection is now working correctly!")
else:
    print(f"\n⚠️  {failed} test(s) failed. Please review the keyword mappings.")
