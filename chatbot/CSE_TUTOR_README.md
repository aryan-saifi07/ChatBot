"""
CSE TUTOR CHATBOT IMPLEMENTATION DOCUMENTATION
===============================================

This document explains the new CSE (Computer Science Engineering) tutor chatbot system
integrated into the NexusAI Chatbot project.

## OVERVIEW

The CSE Tutor Chatbot is an intelligent, context-aware tutoring assistant that:
- Detects the user's language style (English, Hinglish, or Mixed)
- Provides CSE-focused responses with proper emojis and formatting
- Enforces topic boundaries (only CSE topics)
- Offers both casual and professional responses
- Supports code examples and practical explanations

## NEW MODULES

### 1. prompts.py
Located: `chatbot/prompts.py`

**Contains:**
- `CSE_TUTOR_SYSTEM_PROMPT`: Main system prompt for casual/friendly tutoring
- `CSE_TUTOR_PROFESSIONAL_PROMPT`: Professional tutoring prompt
- `CSE_TUTOR_HINGLISH_PROMPT`: Hinglish-friendly prompt
- `INTENT_PROMPT_MAP`: Topic-specific instruction mappings
- `HINGLISH_KEYWORDS`: Keywords for detecting Hinglish language
- `CSE_TOPICS`: Comprehensive CSE topic keywords
- `NON_CSE_TOPICS`: Non-CSE topics for boundary enforcement

**Key Functions:**
- `get_system_prompt(language_style, include_emojis)`: Get appropriate prompt
- `get_topic_specific_instruction(intent)`: Get topic-specific instructions

**Usage:**
```python
from chatbot.prompts import get_system_prompt

# Get appropriate prompt based on language style
prompt = get_system_prompt(language_style='hinglish')
```

### 2. language_utils.py
Located: `chatbot/language_utils.py`

**Purpose:** Language and tone detection utilities

**Key Functions:**
- `detect_language_style(message)`: Detects 'hinglish', 'english', or 'mixed'
- `detect_non_cse_topic(message)`: Checks if message is about non-CSE topics
- `get_boundary_response(language_style, is_non_cse)`: Returns boundary messages
- `format_response_with_emojis(response, topic)`: Adds relevant emojis
- `is_question(message)`: Checks if message is a question
- `is_request_for_code(message)`: Detects code example requests
- `should_provide_code_example(message)`: Determines if code is needed
- `detect_topic_from_keywords(message)`: Detects CSE topic from keywords
- `clean_message_for_processing(message)`: Cleans input for processing

**Usage:**
```python
from chatbot.language_utils import detect_language_style, detect_non_cse_topic

# Detect user language style
style = detect_language_style("Bhai, python kya hai?")  # Returns 'hinglish'

# Check if topic is non-CSE
is_off_topic = detect_non_cse_topic("Tell me about cricket")  # Returns True
```

### 3. emoji_utils.py
Located: `chatbot/emoji_utils.py`

**Purpose:** Emoji mappings and response formatting

**Key Components:**
- `EMOJI_MAP`: Comprehensive emoji-to-keyword mapping
- `RESPONSE_TEMPLATES`: Pre-defined response format templates
- `COLORS`: Terminal color codes

**Key Functions:**
- `get_emoji(keyword)`: Get emoji for any keyword
- `format_definition(title, definition)`: Format definitions
- `format_key_points(points)`: Format bullet points
- `format_code_example(code, language)`: Format code blocks
- `format_tip(tip)`: Format helpful tips
- `format_important(content)`: Highlight important info
- `add_encouragement(response, language_style)`: Add encouragement
- `format_hinglish_response(content, topic)`: Format Hinglish responses

**Usage:**
```python
from chatbot.emoji_utils import format_code_example, get_emoji

# Get emoji for a topic
emoji = get_emoji("python")  # Returns '🐍'

# Format code example
formatted_code = format_code_example(
    code='print("Hello, World!")',
    language='python'
)
```

## UPDATED FILES

### chatbot/views.py
**Changes Made:**
1. Added imports for new modules
2. Added `generate_cse_tutor_response()` function
3. Updated `send_message()` to use CSE tutor system prompt
4. Replaced hardcoded system prompt with `CSE_TUTOR_SYSTEM_PROMPT`

**Key New Function:**
```python
def generate_cse_tutor_response(message: str, language_style: str = None) -> str:
    """
    Generate a CSE tutor response using new system prompt and language detection.
    
    - Auto-detects language style if not provided
    - Checks for non-CSE topics and provides boundary messages
    - Detects topic from keywords
    - Generates contextual responses
    - Adds code examples if needed
    """
```

## LANGUAGE DETECTION SYSTEM

### How It Works:

1. **Hinglish Detection:**
   - Looks for casual Hindi/Hinglish keywords: "bhai", "yaar", "arre", etc.
   - Detects Hindi suffixes: "kya", "hai", "kar", etc.
   - Scores based on keyword frequency
   - Threshold: >= 2 hinglish indicators = hinglish style

2. **English Detection:**
   - Looks for formal English phrases: "please", "could you", "would you"
   - Checks for proper sentence structure
   - Scores based on indicators
   - Threshold: >= 2 english indicators = english style

3. **Mixed/Default:**
   - Falls back to mixed mode if neither is clearly detected
   - Can auto-adapt to user's preference over time

### Examples:
```
User: "python" → Mixed (will adapt to context)
User: "python kya hai bhai" → Hinglish
User: "Can you explain Python?" → English
User: "bhai, explain recursion" → Hinglish
User: "Define recursion" → English
```

## RESPONSE FLOW

```
User Input
    ↓
Built-in Response Check (greetings, common questions)
    ├─ YES → Return built-in response
    ↓
Language Style Detection
    ↓
Non-CSE Topic Check
    ├─ YES → Return boundary message (language-appropriate)
    ↓
Topic Detection from Keywords
    ↓
Intent Prediction (existing ML model)
    ↓
Generate Response
    ├─ Has specific intent → Use INTENT_RESPONSES
    ├─ Code example needed → Add 👨‍💻 section
    ├─ Format with emojis → Add relevant emojis
    ↓
Add to Message History
    ↓
Return to User
```

## EMOJI SYSTEM

### Topic Emojis:
- Python: 🐍
- Java: ☕
- C++: ⚙️
- JavaScript: 📜
- Operating Systems: 💾
- Database: 🗄️
- Networks: 🔗
- Algorithms: 🧮

### Concept Emojis:
- Definition: 💡
- Important: 🔥
- Correct: ✅
- Example: 👨‍💻
- Tip: 💡
- Warning: ⚠️
- Key Note: 📌
- Tricky: 🤔

## BOUNDARY ENFORCEMENT

### Non-CSE Topics:
The chatbot only answers CSE-related questions. Non-CSE topics include:
- Politics, Sports, Entertainment
- General Knowledge, Current Affairs
- Personal Advice, Relationships
- Health, Cooking, etc.

### Boundary Responses:

**Hinglish:**
"Bhai, mera kaam sirf CSE hai 😄 Koi coding ya tech sawaal ho toh batao!"

**English:**
"I only help with Computer Science Engineering topics! 😄 Please ask about programming, data structures, algorithms, or any CSE-related subject."

## SUPPORTED CSE TOPICS

### Programming Languages:
- Python, Java, C, C++, JavaScript, Go, Rust, etc.

### Core CSE:
- Data Structures
- Algorithms & Complexity Analysis
- Operating Systems
- Database Management Systems
- Computer Networks
- Object-Oriented Programming
- Web Development
- Machine Learning & AI
- Cloud Computing & DevOps
- Design Patterns & Software Engineering

## CONFIGURATION & CUSTOMIZATION

### To Change System Prompt:
1. Edit `prompts.py`
2. Modify `CSE_TUTOR_SYSTEM_PROMPT` or create new prompt
3. Update `get_system_prompt()` function if needed

### To Add New CSE Topics:
1. Add keywords to `CSE_TOPICS` dict in `prompts.py`
2. Add intent responses to `INTENT_RESPONSES` in `views.py` (existing)
3. Add corresponding emoji in `emoji_utils.py` if new

### To Add Non-CSE Topics for Blocking:
1. Add keywords to `NON_CSE_TOPICS` in `prompts.py`

### To Customize Emojis:
1. Edit `EMOJI_MAP` in `emoji_utils.py`
2. Use appropriate Unicode emojis

## EXAMPLE INTERACTIONS

### Example 1: Hinglish Question about Python
```
User: "Bhai, python mein loop kaise likthe hain?"
Detection: Hinglish style, Python topic
Response: 🐍 [Hinglish explanation with emojis and code example]
```

### Example 2: English Question about Data Structures
```
User: "Explain binary search tree with complexity analysis"
Detection: English style, Data Structures topic
Response: 💡 [Professional explanation with 📌 key points and 👨‍💻 code example]
```

### Example 3: Non-CSE Question
```
User: "Who won the cricket match today?"
Detection: Non-CSE topic, English style
Response: "I only help with Computer Science Engineering topics! 😄 Please ask about..."
```

### Example 4: Simple Greeting
```
User: "Hi"
Detection: Built-in response exists
Response: "Hello! How can I assist you?" (random from built-ins)
```

## INTEGRATION WITH AI APIS (Future Enhancement)

The `api_messages` list is prepared with the CSE tutor system prompt:
```python
api_messages = [
    {
        "role": "system",
        "content": CSE_TUTOR_SYSTEM_PROMPT,
    }
]
```

To integrate with OpenAI, Anthropic, or Gemini:
1. Use `api_messages` with your API calls
2. The system prompt will guide AI responses as a CSE tutor
3. Uncomment the `call_ai_api()` function in views.py if you want advanced AI

## TESTING THE CHATBOT

### Test Cases:

1. **Language Detection:**
   - "Python" → Should adapt to context
   - "Bhai, python kya hai?" → Should use Hinglish
   - "Please explain Python." → Should use English

2. **Topic Detection:**
   - "What is a linked list?" → Data Structures
   - "How do I use Python loops?" → Python
   - "Explain database normalization" → DBMS

3. **Boundary Checking:**
   - "Tell me about cricket" → Boundary response
   - "What is a network?" → CSE response (not about sports)

4. **Code Examples:**
   - "Show me a Python function" → Should include code example
   - "Explain recursion with code" → Should include code example

## FUTURE ENHANCEMENTS

1. **Persistent Language Preference:** Remember user's language style
2. **Difficulty Levels:** Beginner/Intermediate/Advanced responses
3. **Progress Tracking:** Track what topics user has learned
4. **Interactive Quizzes:** Add mini-quizzes after explanations
5. **Code Sandbox:** Execute and test provided code examples
6. **Video Tutorials:** Link to relevant video tutorials
7. **Practice Problems:** Suggest practice problems for topics
8. **Performance Analytics:** Track user learning progress

## TROUBLESHOOTING

### Issue: Wrong language detected
**Solution:** Language detection improves with more hinglish keywords. Add more to `HINGLISH_KEYWORDS` if needed.

### Issue: Topic not detected
**Solution:** Add keywords to `CSE_TOPICS` dict in `prompts.py`

### Issue: Emoji not showing
**Solution:** Ensure terminal/browser supports Unicode emojis

### Issue: Response too generic
**Solution:** Check that topic was correctly detected. Add more specific INTENT_RESPONSES.

## FILES SUMMARY

```
chatbot/
├── prompts.py (NEW) - System prompts and configuration
├── language_utils.py (NEW) - Language detection utilities
├── emoji_utils.py (NEW) - Emoji mappings and formatting
├── views.py (UPDATED) - Main view logic with CSE tutor integration
├── models.py - Database models (unchanged)
├── urls.py - URL routing (unchanged)
└── ... other files
```

## DEPENDENCIES

The CSE tutor implementation uses only existing dependencies:
- No new packages required
- Uses Python standard library (re, typing, random)
- Compatible with Django 4.2+
- Works with existing ML model and storage

## SUPPORT & CONTRIBUTIONS

For questions or to contribute:
1. Check existing prompts and utilities
2. Follow existing code style
3. Add comprehensive docstrings
4. Test with various inputs before committing

---

Last Updated: April 2026
Version: 1.0
"""

pass  # This is documentation, no executable code needed
