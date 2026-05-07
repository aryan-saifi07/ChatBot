"""
Emoji and Formatting Utilities for CSE Tutor Chatbot
Provides emoji mappings and formatting functions for enhanced visual communication.
"""

# Emoji Mapping
EMOJI_MAP = {
    # Programming Languages
    "python": "🐍",
    "java": "☕",
    "cpp": "⚙️",
    "c": "🔧",
    "javascript": "📜",
    "rust": "🦀",
    "golang": "🐹",
    
    # Concepts
    "definition": "💡",
    "concept": "🧠",
    "important": "🔥",
    "correct": "✅",
    "wrong": "❌",
    "tip": "💡",
    "note": "📌",
    "warning": "⚠️",
    "example": "👨‍💻",
    "tricky": "🤔",
    "easy": "😄",
    "hard": "😰",
    "fun": "🎉",
    
    # Data Structures
    "array": "📊",
    "list": "📝",
    "tree": "🌳",
    "graph": "🕸️",
    "stack": "📚",
    "queue": "🚶",
    "hash": "🔐",
    "linked_list": "⛓️",
    
    # Topics
    "os": "💾",
    "database": "🗄️",
    "network": "🔗",
    "web": "🌐",
    "ai": "🤖",
    "ml": "📈",
    "algorithm": "🧮",
    "complexity": "⏱️",
    
    # Actions
    "code": "💻",
    "output": "📤",
    "input": "📥",
    "error": "🚨",
    "debug": "🐛",
    "optimize": "⚡",
    "performance": "🚀",
    "memory": "💾",
    "cpu": "⚙️",
}

# Response Format Templates
RESPONSE_TEMPLATES = {
    "definition": """💡 **Definition:**
{content}

🧩 **Explanation:**
{explanation}

📌 **Key Points:**
{key_points}""",
    
    "code_example": """👨‍💻 **Code Example:**
```{language}
{code}
```""",
    
    "comparison": """🔄 **Comparison:**
{comparison}""",
    
    "hinglish_casual": """Arre bhai! 😄
{content}

🔥 **Important:**
{important}

💡 **Tip:**
{tip}""",
}

# Color codes for terminal output (if needed)
COLORS = {
    "RESET": "\033[0m",
    "BOLD": "\033[1m",
    "DIM": "\033[2m",
    "ITALIC": "\033[3m",
    "UNDERLINE": "\033[4m",
    "RED": "\033[91m",
    "GREEN": "\033[92m",
    "YELLOW": "\033[93m",
    "BLUE": "\033[94m",
    "MAGENTA": "\033[95m",
    "CYAN": "\033[96m",
}


def get_emoji(keyword: str) -> str:
    """
    Get emoji for a keyword.
    
    Args:
        keyword: The keyword to get emoji for (lowercase, use underscore for multi-word)
        
    Returns:
        Emoji string or empty string if not found
    """
    return EMOJI_MAP.get(keyword.lower(), "")


def format_definition(title: str, definition: str) -> str:
    """Format a definition with emoji and bold title."""
    emoji = get_emoji("definition")
    return f"{emoji} **{title}:**\n{definition}"


def format_key_points(points: list) -> str:
    """Format a list of key points with bullet markers."""
    emoji = get_emoji("note")
    formatted = f"\n{emoji} **Key Points:**\n"
    for point in points:
        formatted += f"  • {point}\n"
    return formatted


def format_code_example(code: str, language: str = "python") -> str:
    """Format a code example with syntax highlighting indicator."""
    emoji = get_emoji("example")
    template = RESPONSE_TEMPLATES["code_example"]
    return template.format(language=language, code=code)


def format_tip(tip: str) -> str:
    """Format a helpful tip."""
    emoji = get_emoji("tip")
    return f"{emoji} **Tip:** {tip}"


def format_important(content: str) -> str:
    """Format important information."""
    emoji = get_emoji("important")
    return f"{emoji} **Important:** {content}"


def format_warning(warning: str) -> str:
    """Format a warning message."""
    emoji = get_emoji("warning")
    return f"{emoji} **Warning:** {warning}"


def format_comparison(title: str, item1: str, item2: str) -> str:
    """Format a comparison between two items."""
    emoji = get_emoji("comparison")
    return f"""{emoji} **{title}:**

**vs**

{item1}

---

{item2}"""


def add_encouragement(response: str, language_style: str = "english") -> str:
    """Add encouragement at the end of response."""
    if language_style == "hinglish":
        encouragements = [
            "\n\n😄 Samajh mein aaya? Agar aur questions hain toh poochen bhai!",
            "\n\n🔥 Chill kar, practice karte rahenge! Samajh aa jayega!",
            "\n\n💪 Tu kar sakta hai! Ek dum simple hai!",
        ]
    else:
        encouragements = [
            "\n\n😄 Does this make sense? Feel free to ask if you have more questions!",
            "\n\n🔥 Keep practicing! You'll master this!",
            "\n\n💪 You've got this! It's easier than it looks!",
        ]
    
    import random
    return response + random.choice(encouragements)


def format_hinglish_response(content: str, topic: str = None) -> str:
    """Format response in friendly Hinglish style with emojis."""
    if topic:
        emoji = get_emoji(topic)
        return f"{emoji} {content}"
    return content


def create_response_with_sections(title: str, sections: dict) -> str:
    """
    Create a multi-section response.
    
    Args:
        title: Response title
        sections: Dictionary with section names and content
        
    Returns:
        Formatted multi-section response
    """
    response = f"## {title}\n\n"
    for section_name, section_content in sections.items():
        response += f"### {section_name}\n{section_content}\n\n"
    return response


def highlight_syntax_keywords(code: str, language: str = "python") -> str:
    """Add markdown code highlighting (not terminal ANSI codes)."""
    return f"```{language}\n{code}\n```"
