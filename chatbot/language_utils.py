"""
Language and Tone Detection Utilities for CSE Tutor Chatbot
Handles language style detection (Hinglish vs English) and tone-appropriate responses.
"""

import re
from typing import Tuple

from .prompts import HINGLISH_KEYWORDS, NON_CSE_TOPICS
from .emoji_utils import get_emoji


def detect_language_style(message: str) -> str:
    """
    Detect if the user is using Hinglish, English, or mixed language.
    
    Args:
        message: User's input message
        
    Returns:
        'hinglish', 'english', or 'mixed'
    """
    msg_lower = message.lower()
    
    # Count indicators
    hinglish_score = 0
    english_score = 0
    
    # Check for Hinglish keywords
    for keyword in HINGLISH_KEYWORDS.get("casual", []):
        if keyword in msg_lower:
            hinglish_score += 2
    
    for keyword in HINGLISH_KEYWORDS.get("hindi_suffix", []):
        if re.search(rf'\b{keyword}\b', msg_lower):
            hinglish_score += 1
    
    for keyword in HINGLISH_KEYWORDS.get("confusion", []):
        if keyword in msg_lower:
            hinglish_score += 3
    
    # Check for English indicators
    if "please" in msg_lower or "could you" in msg_lower or "would you" in msg_lower:
        english_score += 2
    
    if msg_lower.startswith(("what is", "explain", "how to", "tell me", "define")):
        english_score += 1
    
    # Check for proper English sentence structure
    if re.match(r'^[A-Z].*\.$', message):
        english_score += 1
    
    # Determine the style
    if hinglish_score > english_score and hinglish_score >= 2:
        return "hinglish"
    elif english_score >= 2:
        return "english"
    else:
        return "mixed"


def detect_non_cse_topic(message: str) -> bool:
    """
    Detect if the message is about non-CSE topics.
    
    Args:
        message: User's input message
        
    Returns:
        True if it's a non-CSE topic, False otherwise
    """
    msg_lower = message.lower()
    
    for topic in NON_CSE_TOPICS:
        if topic in msg_lower:
            return True
    
    return False


def get_boundary_response(language_style: str, is_non_cse: bool = False) -> str:
    """
    Generate appropriate boundary/boundary-crossing response.
    
    Args:
        language_style: 'hinglish', 'english', or 'mixed'
        is_non_cse: Whether it's a non-CSE question
        
    Returns:
        Appropriate boundary response
    """
    if is_non_cse:
        if language_style == "hinglish":
            return "Bhai, mera kaam sirf CSE hai 😄 Koi coding ya tech sawaal ho toh batao!"
        else:
            return "I only help with Computer Science Engineering topics! 😄 Please ask about programming, data structures, algorithms, or any CSE-related subject."
    
    # Generic non-CSE response
    if language_style == "hinglish":
        return "Arre, ye CSE se related nahi lagta! 🤔 Python, database, algorithm, ya network jaise topic pooch! 💻"
    else:
        return "That doesn't seem to be a CSE topic. 🤔 Please ask about programming, databases, networks, or other CS subjects! 💻"


def format_response_with_emojis(response: str, topic: str = None) -> str:
    """
    Format response with appropriate emojis based on topic.
    
    Args:
        response: The response text to format
        topic: The CSE topic (optional, for emoji selection)
        
    Returns:
        Formatted response with emojis
    """
    # Add topic-specific emoji prefix if available
    emoji_map = {
        "python": "🐍",
        "java": "☕",
        "cpp": "⚙️",
        "web": "🌐",
        "os": "💾",
        "dbms": "🗄️",
        "networks": "🔗",
        "dsa": "🌳",
        "ai_ml": "🤖",
        "oops": "🎯",
    }
    
    if topic and topic in emoji_map:
        response = f"{emoji_map[topic]} {response}"
    
    return response


def is_question(message: str) -> bool:
    """Check if message is a question."""
    return '?' in message or any(
        message.lower().startswith(word) for word in 
        ["what", "why", "how", "where", "when", "who", "can you", "could you", "would you"]
    )


def is_request_for_code(message: str) -> bool:
    """Check if user is asking for code examples."""
    code_keywords = ["code", "example", "show", "write", "how to", "implement", "program"]
    return any(keyword in message.lower() for keyword in code_keywords)


def get_language_appropriate_greeting(language_style: str) -> str:
    """Get a greeting in the appropriate language style."""
    if language_style == "hinglish":
        greetings = [
            "Arre bhai! 😄 Kya sawaal hai?",
            "Sun, kya topic samjhana hai? 🤔",
            "Arre, CSE mein kya help chahiye? 💻",
        ]
    else:
        greetings = [
            "Hey there! 👋 What CSE topic would you like to learn about?",
            "Hello! I'm here to help you understand any CSE concept! 📚",
            "Hi! What can I explain for you today? 💡",
        ]
    
    import random
    return random.choice(greetings)


def should_provide_code_example(message: str) -> bool:
    """Determine if a code example is needed based on the message."""
    code_triggers = [
        "code", "example", "show", "write", "implement", "how to",
        "program", "syntax", "function", "class", "loop", "algorithm"
    ]
    msg_lower = message.lower()
    return any(trigger in msg_lower for trigger in code_triggers)


def clean_message_for_processing(message: str) -> str:
    """Remove noise and clean message for intent detection."""
    # Remove extra spaces
    message = ' '.join(message.split())
    # Remove leading/trailing punctuation
    message = message.strip('.,!?;:')
    return message


def detect_topic_from_keywords(message: str) -> str:
    """
    Try to detect the main CSE topic from keywords.
    
    Args:
        message: User's input message
        
    Returns:
        Detected topic or None
    """
    from .prompts import CSE_TOPICS
    import re
    
    msg_lower = message.lower()
    
    # First, prioritize longer, more specific keywords
    # Sort by keyword length (descending) to match longest first
    for topic, keywords in CSE_TOPICS.items():
        sorted_keywords = sorted(keywords, key=len, reverse=True)
        for keyword in sorted_keywords:
            # Use word boundary for single words, but allow partial for multi-word phrases
            if len(keyword.split()) > 1:
                # Multi-word phrase - allow anywhere in message
                if keyword in msg_lower:
                    return topic
            else:
                # Single word - use word boundaries to avoid partial matches
                pattern = r'\b' + re.escape(keyword) + r'\b'
                if re.search(pattern, msg_lower):
                    return topic
    
    return None

