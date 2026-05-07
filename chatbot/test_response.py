import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from chatbot.views import INTENT_RESPONSES

print("=" * 70)
print("NEW ALGORITHM RESPONSE")
print("=" * 70)
print("\nOld Response: 'Common algorithm ideas include sorting, searching, recursion, and dynamic programming.'")
print("\nNew Response:")
print(INTENT_RESPONSES["algorithms"][0])
