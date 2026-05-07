import json
import logging
import random
import uuid
from urllib import error, request

from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Conversation, Message
from .prompts import (
    get_system_prompt, 
    get_topic_specific_instruction,
    CSE_TUTOR_SYSTEM_PROMPT
)
from .language_utils import (
    detect_language_style,
    detect_non_cse_topic,
    get_boundary_response,
    format_response_with_emojis,
    should_provide_code_example,
    detect_topic_from_keywords,
)

# ML imports
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import nltk
from nltk.corpus import stopwords
import pickle
import os

logger = logging.getLogger(__name__)


BUILTIN_RESPONSES = {
    "hello": [
        "Hello! How can I help you today?",
        "Hi there! What can I do for you?",
        "Hey! Great to see you. What's on your mind?",
    ],
    "hi": [
        "Hi! How can I assist you?",
        "Hello! What can I help you with today?",
    ],
    "how are you": [
        "I'm doing great, thanks for asking! How about you?",
        "I'm functioning perfectly! Ready to help you with anything.",
    ],
    "help": [
        "Sure! I can answer questions, have conversations, help brainstorm ideas, explain concepts, and much more. Just ask away!"
    ],
    "confuse": [
        "😊 No worries bhai! Confusion is normal when learning new topics. Here's what you can do:\n\n✅ **Try being specific** - Ask about something concrete, like:\n   • 'Python mein loop kaise likhte hain?'\n   • 'What is a data structure?'\n   • 'Explain binary search algorithm'\n\n💡 **Ask step by step** - Break down complex topics:\n   • First understand the basics\n   • Then learn advanced concepts\n   • Finally see real-world examples\n\n🤔 **What topic are you struggling with?** I'm here to help explain it in simple terms! 😄"
    ],
    "confused": [
        "😊 No worries bhai! Confusion is normal when learning new topics. Here's what you can do:\n\n✅ **Try being specific** - Ask about something concrete, like:\n   • 'Python mein loop kaise likhte hain?'\n   • 'What is a data structure?'\n   • 'Explain binary search algorithm'\n\n💡 **Ask step by step** - Break down complex topics:\n   • First understand the basics\n   • Then learn advanced concepts\n   • Finally see real-world examples\n\n🤔 **What topic are you struggling with?** I'm here to help explain it in simple terms! 😄"
    ],
    "samajh nahi": [
        "😊 Koi baat nahi bhai! Samajhna normal hai jab naye topics seekh rahe ho. Yeh try karo:\n\n✅ **Specific socho** - Concrete sawaal pooch:\n   • 'Python mein loop kaise likhte hain?'\n   • 'Data structure kya hai?'\n   • 'Binary search explain kar'\n\n💡 **Step by step socho** - Complex topics ko break karo:\n   • Pehle basics samajh\n   • Phir advanced seekh\n   • Aakhir mein real examples dekh\n\n🤔 **Kaun sa topic samajh nahi aaya?** Main simple words mein explain dunga! 😄"
    ],
    "dimag": [
        "😊 Koi baat nahi! Iska matlab topic difficult lag raha hai. Samjhne ke liye specific example le:\n\n✅ **Concrete example** - Pehle basics se start karo\n✅ **Step by step** - Ek ek point samajh\n✅ **Implement karo** - Practical ka try kar\n\n🤔 **Main kaun sa topic samajhau?** Bolde yaar! 😄"
    ],
    "bye": [
        "Goodbye! Have a wonderful day!",
        "See you later! Feel free to come back anytime.",
    ],
    "thanks": [
        "You're welcome!",
        "Happy to help!",
        "Anytime! Is there anything else you need?",
    ],
    "what can you do": [
        "I can chat with you, answer questions, help you brainstorm, explain complex topics, write content, and much more! Try asking me anything."
    ],
    "who are you": [
        "I'm an AI chatbot built with Django and Python. I'm here to assist you with whatever you need!"
    ],
}

# ML Training Data
TRAINING_DATA = [
    # Greetings
    ("hello", "greeting"),
    ("hi", "greeting"),
    ("hey", "greeting"),
    ("good morning", "greeting"),
    ("good afternoon", "greeting"),
    ("good evening", "greeting"),
    ("howdy", "greeting"),
    ("greetings", "greeting"),
    ("what's up", "greeting"),
    ("how are you", "greeting"),
    ("nice to meet you", "greeting"),
    ("pleased to meet you", "greeting"),
    ("welcome", "greeting"),
    ("thank you", "greeting"),
    ("thanks", "greeting"),
    ("bye", "greeting"),
    ("goodbye", "greeting"),
    ("see you later", "greeting"),
    ("take care", "greeting"),
    ("farewell", "greeting"),

    # Operating Systems
    ("what is an operating system", "os"),
    ("explain processes and threads", "os"),
    ("what is virtual memory", "os"),
    ("how does scheduling work", "os"),
    ("what is paging", "os"),
    ("explain deadlock", "os"),
    ("difference between kernel and user mode", "os"),

    # DBMS
    ("what is a database", "dbms"),
    ("explain normalization", "dbms"),
    ("what is SQL", "dbms"),
    ("difference between relational and non relational databases", "dbms"),
    ("what is a transaction", "dbms"),
    ("explain ACID properties", "dbms"),
    ("what is indexing", "dbms"),

    # Computer Networks
    ("what is a network", "networks"),
    ("explain TCP IP", "networks"),
    ("what is routing", "networks"),
    ("difference between LAN and WAN", "networks"),
    ("what is HTTP", "networks"),
    ("how does DNS work", "networks"),
    ("what is bandwidth", "networks"),

    # Data Structures
    ("what is a data structure", "data_structures"),
    ("explain arrays", "data_structures"),
    ("what is a linked list", "data_structures"),
    ("difference between stack and queue", "data_structures"),
    ("what is a tree", "data_structures"),
    ("explain hash table", "data_structures"),
    ("what is a graph", "data_structures"),

    # Algorithms
    ("what is an algorithm", "algorithms"),
    ("explain sorting algorithms", "algorithms"),
    ("what is time complexity", "algorithms"),
    ("what is Big O notation", "algorithms"),
    ("difference between greedy and dynamic programming", "algorithms"),
    ("what is binary search", "algorithms"),
    ("explain recursion", "algorithms"),

    # Python
    ("what is python programming", "python"),
    ("explain Python list", "python"),
    ("how to write a for loop in python", "python"),
    ("what is a function in python", "python"),
    ("explain python dictionaries", "python"),
    ("what is a class in python", "python"),
    ("how to handle errors in python", "python"),

    # AI / ML
    ("what is machine learning", "ai_ml"),
    ("explain supervised learning", "ai_ml"),
    ("what is neural network", "ai_ml"),
    ("difference between AI and ML", "ai_ml"),
    ("what is deep learning", "ai_ml"),
    ("explain classification", "ai_ml"),
    ("what is regression", "ai_ml"),

    # Software Engineering
    ("what is software engineering", "software_engineering"),
    ("explain software development life cycle", "software_engineering"),
    ("what is version control", "software_engineering"),
    ("what is testing", "software_engineering"),
    ("explain agile methodology", "software_engineering"),
    ("what is code review", "software_engineering"),
    ("what is design pattern", "software_engineering"),
]

# Responses for each intent
INTENT_RESPONSES = {
    "greeting": [
        "Hello! How can I help you today?",
        "Hi there! What can I do for you?",
        "Hey! Great to see you. What's on your mind?",
        "Greetings! How may I assist you?",
    ],
    "os": [
        "💾 **Operating System (OS) - Explained!**\n\n💡 **Definition:** An OS is system software that acts as an intermediary between users and computer hardware.\n\n🧩 **How it Works:**\nThe OS manages:\n• **Processes & Threads** - Running applications and their tasks\n• **Memory Management** - RAM allocation and virtual memory\n• **File Systems** - Storing and organizing data\n• **CPU Scheduling** - Deciding which process runs when\n• **Input/Output** - Managing devices like keyboard, mouse, printer\n\n📌 **Key Concepts:**\n✅ Kernel - Core of OS with full hardware access\n✅ User Mode - Restricted access for applications\n✅ Deadlock - When processes wait for each other infinitely\n✅ Paging & Swapping - Virtual memory techniques\n\n🔥 **Real-World Example:** When you open multiple apps, the OS decides when each gets CPU time!",
        "🐧 **Operating Systems - Simple Breakdown**\n\nThink of an OS as the **manager of your computer**!\n\n• It runs your programs (Chrome, VS Code, etc.)\n• It manages your files (Documents, Pictures, etc.)\n• It controls hardware (keyboard, mouse, hard drive)\n• It prevents programs from crashing each other\n\n💻 **Common Operating Systems:**\n- Linux\n- Windows\n- macOS\n- iOS & Android\n\nWithout an OS, you couldn't use your computer!",
    ],
    "dbms": [
        "🗄️ **Database Management System (DBMS) - Complete Guide**\n\n💡 **Definition:** A DBMS is software that stores, retrieves, organizes, and manages data efficiently.\n\n🧩 **What DBMS Does:**\n• Stores data in structured tables\n• Ensures data consistency and integrity\n• Allows quick searching and filtering\n• Handles multiple users accessing data simultaneously\n• Provides backup and recovery\n\n📌 **Important Concepts:**\n✅ **SQL** - Language to query databases\n✅ **Normalization** - Organizing data to reduce redundancy\n✅ **ACID Properties** - Atomicity, Consistency, Isolation, Durability\n✅ **Indexing** - Fast data retrieval using indexes\n✅ **Transactions** - Operations that must complete fully or not at all\n\n💾 **Types of DBMS:**\n- Relational (MySQL, PostgreSQL, Oracle)\n- NoSQL (MongoDB, Redis)\n- Hierarchical and Network DBMS\n\n🔥 **Example:** When you bank online, DBMS keeps your money safe and processes transfers!",
        "📊 **Database Basics**\n\nA DBMS is like a **digital filing cabinet** for your data!\n\n🎯 **Main Jobs:**\n• Organize data in tables (like spreadsheets)\n• Find specific data quickly\n• Keep data safe and accurate\n• Let multiple people access data\n\n📌 **You Already Use DBMS:**\n- Instagram - stores millions of photos\n- Gmail - stores your emails\n- Netflix - stores movies and your watchlist\n\n💡 **Why it matters:** Without DBMS, companies couldn't manage billions of data records!",
    ],
    "networks": [
        "🔗 **Computer Networks - Detailed Explanation**\n\n💡 **Definition:** A computer network connects multiple devices to share data and resources.\n\n🧩 **How Networks Work:**\nDevices communicate using:\n• **IP Addresses** - Like home addresses for computers (192.168.1.1)\n• **Protocols** - Rules for communication (TCP, UDP, HTTP, FTP)\n• **Routers** - Devices that direct data between networks\n• **Switches** - Connect devices within a network\n\n📌 **Network Models:**\n✅ **OSI Model** - 7 layers of network communication\n✅ **TCP/IP Model** - 4 layers (more commonly used)\n✅ **LAN** - Local Area Network (your office/home)\n✅ **WAN** - Wide Area Network (internet-wide)\n\n💻 **Key Protocols:**\n- HTTP/HTTPS - Web browsing\n- DNS - Domain name resolution\n- SMTP/POP3 - Email\n- SSH - Secure remote access\n\n🔥 **Real Example:** When you visit google.com, your request travels through routers using TCP/IP!",
        "🌐 **Computer Networks Made Simple**\n\nA network is like a **postal system for computers**!\n\n📮 **How Messages Travel:**\n1. You type something (data)\n2. Your computer breaks it into packets\n3. Router sends packets across the internet\n4. Packets reach the destination\n5. They reassemble into the original message\n\n🔄 **Types of Networks:**\n- **LAN** - Your home/office network (fast, local)\n- **WAN** - Internet connecting cities (slower, global)\n- **WiFi** - Wireless connection\n- **Ethernet** - Wired connection\n\n💡 **Why Networks Matter:** Without networks, there'd be no internet, no email, no video calls!",
    ],
    "data_structures": [
        "🌳 **Data Structures - Comprehensive Guide**\n\n💡 **Definition:** A data structure is a way to organize and store data for efficient access and modification.\n\n🧩 **Why They Matter:**\nDifferent structures are best for different jobs:\n• **Arrays** - Fast access by position, slow insertion\n• **Linked Lists** - Easy insertion/deletion, slower search\n• **Stacks** - Last-In-First-Out (LIFO) operations\n• **Queues** - First-In-First-Out (FIFO) operations\n• **Trees** - Hierarchical data, fast search\n• **Graphs** - Complex relationships\n• **Hash Tables** - Super fast lookup by key\n\n📊 **Time Complexity Examples:**\n✅ Array access - O(1) - instant\n✅ Linear search - O(n) - depends on size\n✅ Binary search - O(log n) - very fast\n✅ Hash lookup - O(1) - instant\n\n🔥 **Real-World Use:**\n- Facebook uses Graphs for friend connections\n- Google uses Hash Tables for fast searches\n- Browser uses Stack for back button history",
        "📦 **Data Structures Explained Simply**\n\nA data structure is a **container for organizing data**!\n\n🎯 **Common Types:**\n\n📝 **Array** - Like a row of boxes\n✅ Fast to find item by position\n❌ Slow to insert in middle\n\n⛓️ **Linked List** - Like a train with connected cars\n✅ Easy to add/remove items\n❌ Slow to find specific item\n\n📚 **Stack** - Like a stack of plates\n✅ Add/remove from top only\n✅ Great for undo functionality\n\n🚶 **Queue** - Like a line at a bank\n✅ First person served first\n✅ Great for scheduling\n\n🌳 **Tree** - Like a family tree\n✅ Fast searching\n✅ Organizes hierarchical data\n\n💡 **Choosing Right Structure = Efficient Code!**",
    ],
    "algorithms": [
        "🧮 **Algorithms - Complete Explanation**\n\n💡 **Definition:** An algorithm is a step-by-step procedure to solve a problem or accomplish a task.\n\n🧩 **Key Algorithm Types:**\n\n1️⃣ **Sorting Algorithms**\n✅ Bubble Sort - Simple but slow O(n²)\n✅ Merge Sort - Fast O(n log n)\n✅ Quick Sort - Average case O(n log n)\n✅ Heap Sort - Efficient O(n log n)\n\n2️⃣ **Searching Algorithms**\n✅ Linear Search - Check each item O(n)\n✅ Binary Search - Divide & conquer O(log n) ⭐\n\n3️⃣ **Special Techniques**\n✅ Recursion - Function calling itself\n✅ Dynamic Programming - Solving overlapping subproblems\n✅ Greedy Algorithms - Choose best option at each step\n\n📌 **Complexity Analysis:**\n• **Big O Notation** - Worst-case scenario\n• O(1) - Constant time (fastest)\n• O(log n) - Logarithmic\n• O(n) - Linear\n• O(n²) - Quadratic (slower)\n• O(2ⁿ) - Exponential (very slow)\n\n🔥 **Real Example:** When you search on Google, they use optimized algorithms to search billions of pages in milliseconds!",
        "🎯 **Algorithms Made Easy**\n\nAn algorithm is like a **cooking recipe** - step-by-step instructions!\n\n📖 **Simple Example - Find the tallest person:**\nAlgorithm:\n1. Start with first person (assume tallest)\n2. Compare with next person\n3. If taller, update tallest\n4. Repeat until all compared\n5. Return tallest person\n\n⚡ **Why Speed Matters:**\nGood Algorithm (Fast) - Finds person in 0.001 seconds\nBad Algorithm (Slow) - Finds person in 10 seconds\n\n📌 **Common Algorithms:**\n✅ **Sorting** - Arrange data in order\n✅ **Searching** - Find specific data\n✅ **Recursion** - Function using itself\n✅ **Dynamic Programming** - Solve complex problems\n\n🔥 **Career Tip:** Strong algorithm skills = Better programming jobs!",
    ],
    "python": [
        "🐍 **Python Programming - Your Complete Beginner's Guide**\n\n👋 **Hello, Future Programmer!**\nPython is an amazing language that reads almost like English, making it perfect for beginners!\n\n---\n\n💡 **Why Learn Python?**\n✅ Super easy to read and learn\n✅ Used by Google, Netflix, Instagram, Tesla\n✅ Great for web, data science, AI, automation, and games\n✅ Huge community ready to help you\n✅ Jobs everywhere in tech industry\n\n---\n\n✨ **What Can You Build With Python?**\n• 🌐 **Websites** - Using Django or Flask\n• 📊 **Data Analysis** - Process millions of data points\n• 🤖 **AI & Machine Learning** - Create smart programs\n• 🎮 **Games** - Fun projects with Pygame\n• ⚙️ **Automation** - Automate boring tasks\n• 📱 **Desktop Apps** - Build Windows, Mac apps\n\n---\n\n📚 **Step-by-Step Learning Path**\n\n**Step 1: Learn the Basics (1-2 weeks)**\n- Variables (storing data)\n- Data types (numbers, text, lists)\n- Print statements (showing output)\n\n**Step 2: Control Flow (1 week)**\n- If/else statements (making decisions)\n- Loops (repeating actions)\n\n**Step 3: Functions (1 week)**\n- Creating reusable blocks of code\n- Understanding parameters and returns\n\n**Step 4: Data Structures (1-2 weeks)**\n- Lists, tuples, dictionaries\n- Working with collections\n\n**Step 5: Start Building Projects (ongoing)**\n- Build small projects\n- Learn libraries as needed\n\n---\n\n👨‍💻 **Your First Python Code - Hello World!**\n```python\n# This is your first program!\nname = \"Bhai\"\nage = 20\n\nprint(f\"Hi! I'm {name}\")\nprint(f\"I am {age} years old\")\nprint(\"Welcome to Python!\")\n\n# Output:\n# Hi! I'm Bhai\n# I am 20 years old\n# Welcome to Python!\n```\n\n---\n\n🎯 **Practice Tips to Get Good Fast**\n✅ **Code every day** - Even 30 minutes daily beats 1 hour once a week\n✅ **Build projects** - Learn by doing, not just reading\n✅ **Make mistakes** - Errors teach you the most!\n✅ **Join communities** - Stack Overflow, Reddit, Discord\n✅ **Read others' code** - Learn patterns from experienced devs\n✅ **Teach someone** - Explaining makes understanding stick\n\n---\n\n⚠️ **Common Beginner Mistakes**\n❌ **Mistake:** Writing huge chunks of code without testing\n✅ **Fix:** Test small pieces frequently\n\n❌ **Mistake:** Not reading error messages\n✅ **Fix:** Error messages are your friends! They tell you what's wrong\n\n❌ **Mistake:** Copying code without understanding it\n✅ **Fix:** Type it yourself, understand each line\n\n❌ **Mistake:** Trying to learn everything at once\n✅ **Fix:** Master basics first, then move to advanced stuff\n\n❌ **Mistake:** Not using comments\n✅ **Fix:** Write comments explaining your code\n\n---\n\n🔥 **Pro Tips for Success**\n💎 **Tip 1:** Use meaningful variable names\n```python\n# Good ✅\nstudent_age = 20\n\n# Bad ❌\na = 20\n```\n\n💎 **Tip 2:** Break problems into small pieces\n```python\n# Instead of writing everything at once,\n# write 1-2 lines, test it, then add more\n```\n\n💎 **Tip 3:** Use Python's built-in help()\n```python\nhelp(print)  # Shows how to use print function\n```\n\n💎 **Tip 4:** Use online resources\n- Python.org documentation\n- Real Python tutorials\n- YouTube channels (Corey Schafer, Tech with Tim)\n\n---\n\n🚀 **Your Next Steps**\n1. ✅ Install Python on your computer\n2. ✅ Write your first program (the code above)\n3. ✅ Make it print your own name and age\n4. ✅ Try changing the text and run it again\n5. ✅ Move to learning about loops next\n\n---\n\n❓ **What Would You Like to Learn Next?**\n- Want a project roadmap (beginner → expert)?\n- Need help with loops and conditions?\n- Ready for a real project to build?\n- Want practice problems to solve?\n\nLet me know bhai! 😊",
        "🐍 **Python - Beginner's Quick Start**\n\n👋 **Hey! Let's Learn Python Together!**\nPython is the easiest language to start with. It reads like English!\n\n---\n\n💡 **Why Should You Care?**\n✅ Tech companies love Python\n✅ Used for AI, web, games, automation\n✅ Pays really well (high-paying jobs)\n✅ Fun to learn and build with\n\n---\n\n✨ **Cool Stuff You Can Make**\n🌐 Websites (Instagram, Spotify use Python)\n🤖 AI assistants like ChatGPT (uses Python)\n📊 Apps that analyze data\n🎮 Games\n⚙️ Programs that do work for you\n\n---\n\n📖 **Super Simple Example - Your First Program**\n```python\n# Save this in a file called hello.py\n\nname = \"Your Name\"\nage = 20\n\nprint(\"Hello! I'm learning Python\")\nprint(f\"My name is {name}\")\nprint(f\"I'm {age} years old\")\n```\n\n**To run it:**\n1. Save file as hello.py\n2. Open terminal/command prompt\n3. Type: python hello.py\n4. See it work! 🎉\n\n---\n\n🎯 **Learning Path (4 Weeks to Basics)**\n- Week 1: Variables, data types, print\n- Week 2: If/else, making decisions\n- Week 3: Loops, repeating code\n- Week 4: Functions, reusable code\n- After: Build your first project!\n\n---\n\n✅ **Things That Will Help You Learn Faster**\n✓ Code a little every day\n✓ Make mistakes (they teach you!)\n✓ Build projects, don't just read\n✓ Read error messages (they help!)\n✓ Join Python communities\n✓ Watch YouTube tutorials\n\n---\n\n🚫 **Avoid These Mistakes**\n❌ Don't copy-paste code (TYPE it yourself)\n❌ Don't try learning everything at once\n❌ Don't ignore error messages\n❌ Don't code without testing\n❌ Don't give up when stuck!\n\n---\n\n💎 **Quick Pro Tips**\n1. Use clear names for variables (not 'x' or 'a')\n2. Add comments explaining your code\n3. Test your code after writing a few lines\n4. Use Google when stuck (everyone does!)\n5. Practice, practice, practice!\n\n---\n\n🚀 **What To Do Right Now**\n1. Install Python from python.org\n2. Copy the example code above\n3. Save and run it\n4. Change the name and age to yours\n5. Run it again\n6. Celebrate! 🎉\n\n---\n\n❓ **Ready for the Next Step?**\nDo you want to:\n- Learn about loops and conditions?\n- Build a fun project?\n- See more code examples?\n- Get a complete learning roadmap?\n\nTell me! 😊",
    ],
    "ai_ml": [
        "🤖 **Artificial Intelligence & Machine Learning**\n\n💡 **Definitions:**\n• **AI (Artificial Intelligence)** - Machines performing intelligent tasks\n• **ML (Machine Learning)** - Systems learning from data without explicit programming\n\n🧩 **How ML Works:**\n1. **Training** - Feed machine learning examples\n2. **Learning** - Algorithm finds patterns\n3. **Testing** - Test on new data\n4. **Prediction** - Make predictions on unknown data\n\n📌 **Types of ML:**\n✅ **Supervised Learning** - Learning from labeled examples\n   - Classification (predict category)\n   - Regression (predict numbers)\n\n✅ **Unsupervised Learning** - Learning patterns without labels\n   - Clustering (grouping similar items)\n   - Dimensionality reduction\n\n✅ **Reinforcement Learning** - Learning through rewards\n   - Used in game AI\n   - Robotics\n\n🧠 **Deep Learning:**\n• Uses Neural Networks\n• Inspired by brain structure\n• Powers: Image recognition, NLP, ChatGPT\n\n🔥 **Real-World Examples:**\n- Netflix recommendation system (ML)\n- ChatGPT responses (Deep Learning)\n- Face unlock on phones (AI)\n- Gmail spam filter (ML)\n\n💻 **Popular Libraries:**\n- TensorFlow, PyTorch, Scikit-learn, Keras",
        "🤖 **AI & ML Simplified**\n\n💡 **Basic Difference:**\n• **AI** - Making machines smart\n• **ML** - Making machines learn from data\n\n🧩 **Simple Example - Spam Detection:**\n\nOld Way (Hard Coding):\nProgrammer: \"If email has word 'free', mark as spam\"\nProblem: Spammers use \"fre3\" or \"f-r-e-e\"\n\nML Way:\n1. Show machine 1000 spam & normal emails\n2. Machine learns patterns\n3. Machine detects new spam automatically!\n\n📊 **Applications You Use:**\n✅ YouTube recommendations\n✅ Instagram face filters\n✅ Google Maps traffic prediction\n✅ Phone call spam blocking\n✅ Netflix movie suggestions\n\n🔥 **Future:** AI/ML is the fastest-growing field in tech!",
    ],
    "software_engineering": [
        "🏗️ **Software Engineering - Complete Guide**\n\n💡 **Definition:** Software engineering is the systematic design, development, and maintenance of software systems.\n\n🧩 **Software Development Lifecycle (SDLC):**\n\n1️⃣ **Planning** - Define requirements and scope\n2️⃣ **Analysis** - Understand what's needed\n3️⃣ **Design** - Plan architecture and design\n4️⃣ **Development** - Write code\n5️⃣ **Testing** - Find and fix bugs\n6️⃣ **Deployment** - Release to users\n7️⃣ **Maintenance** - Support and updates\n\n📌 **SDLC Methodologies:**\n✅ **Waterfall** - Sequential steps\n✅ **Agile** - Iterative, flexible approach ⭐\n✅ **DevOps** - Development + Operations together\n\n🛠️ **Key Practices:**\n• Version Control (Git)\n• Code Review\n• Automated Testing\n• Continuous Integration\n• Design Patterns\n• Documentation\n\n🔥 **Why It Matters:**\nGood software engineering = Reliable, maintainable, scalable software!\n\n💼 **Typical Team:**\nProduct Manager → Developers → QA Testers → DevOps Engineers",
        "🏢 **Software Engineering Basics**\n\nSoftware engineering is like **building a house** - it needs planning!\n\n📐 **Phases of Building Software:**\n\n1. **Plan** - What do we want to build?\n2. **Design** - How will it work?\n3. **Build** - Write the code\n4. **Test** - Does it work correctly?\n5. **Deploy** - Release to users\n6. **Maintain** - Fix bugs, add features\n\n🎯 **Core Principles:**\n✅ Write clean, readable code\n✅ Don't repeat code (DRY)\n✅ Test thoroughly\n✅ Document everything\n✅ Use version control (Git)\n\n👥 **Team Roles:**\n• Frontend Developer (UI/UX)\n• Backend Developer (Server logic)\n• QA Tester (Quality check)\n• DevOps (Deployment/Infrastructure)\n\n🔥 **Career Insight:** Companies need good software engineers everywhere!",
    ],
}

# ML Model
MODEL_FILE = os.path.join(os.path.dirname(__file__), 'ml_model.pkl')

def train_ml_model():
    """Train and save the ML model."""
    try:
        try:
            stop_words = stopwords.words('english')
        except LookupError:
            nltk.download('stopwords', quiet=True)
            stop_words = stopwords.words('english')
        
        X = [text for text, _ in TRAINING_DATA]
        y = [intent for _, intent in TRAINING_DATA]
        
        pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(stop_words=stop_words, max_features=1000)),
            ('clf', MultinomialNB()),
        ])
        
        pipeline.fit(X, y)
        
        with open(MODEL_FILE, 'wb') as f:
            pickle.dump(pipeline, f)
        
        return pipeline
    except Exception as e:
        logger.error(f"Failed to train ML model: {e}")
        return None

def load_ml_model():
    """Load the ML model if exists, else train it."""
    if os.path.exists(MODEL_FILE):
        try:
            with open(MODEL_FILE, 'rb') as f:
                return pickle.load(f)
        except Exception as e:
            logger.error(f"Failed to load ML model: {e}")
    
    return train_ml_model()


def retrain_ml_model():
    """Retrain the ML model and update the runtime model."""
    global ml_model
    ml_model = train_ml_model()
    return ml_model

# Load or train model
ml_model = load_ml_model()

KEYWORD_INTENT_MAP = {
    "os": [
        "operating system", "process", "thread", "virtual memory", "paging", "deadlock",
        "kernel", "user mode", "scheduling", "cpu scheduling",
    ],
    "dbms": [
        "database", "sql", "transaction", "acid", "normalization", "indexing",
        "relational", "table", "query", "dbms",
    ],
    "networks": [
        "network", "tcp", "ip", "routing", "lan", "wan", "http", "dns", "bandwidth",
    ],
    "data_structures": [
        "data structure", "array", "linked list", "stack", "queue", "tree", "hash table", "graph",
    ],
    "algorithms": [
        "algorithm", "sorting", "search", "complexity", "big o", "recursion", "dynamic programming",
    ],
    "python": [
        "python", "loop", "function", "dictionary", "class", "list", "tuple", "set", "exception",
    ],
    "ai_ml": [
        "machine learning", "ml", "artificial intelligence", "ai", "neural network", "deep learning",
        "supervised", "unsupervised", "classification", "regression",
    ],
    "software_engineering": [
        "software engineering", "sdlc", "testing", "code review", "agile", "design pattern", "version control",
    ],
}

def get_keyword_intent(message: str) -> str | None:
    msg_lower = message.lower()
    for intent, keywords in KEYWORD_INTENT_MAP.items():
        if any(keyword in msg_lower for keyword in keywords):
            return intent
    return None


def predict_intent(message: str) -> str:
    """Predict intent using keyword matching first, then ML model as fallback."""
    global ml_model
    
    # Try keyword matching first (most reliable)
    keyword_intent = get_keyword_intent(message)
    if keyword_intent:
        return keyword_intent
    
    # Fallback to ML model if available
    if ml_model is None:
        ml_model = train_ml_model()

    if ml_model:
        try:
            prediction = ml_model.predict([message.lower()])
            return prediction[0]
        except Exception as e:
            logger.error(f"ML prediction failed: {e}")

    return "unknown"


# ── Greeting Detection & Conversational Response System ──────────────

GREETING_KEYWORDS = {
    "greeting": ["hello", "hi", "hey", "good morning", "good afternoon", "good evening", "howdy", "greetings", "what's up", "how are you", "nice to meet", "welcome", "bhai"],
    "farewell": ["bye", "goodbye", "see you", "take care", "farewell", "catch you", "later", "ttyl"],
    "thanks": ["thank", "thanks", "thankyou", "appreciate", "grateful"],
}

GREETING_RESPONSES = {
    "greeting": [
        "👋 Hey there! I'm NexusAI, your friendly CSE tutor! How can I help you today?",
        "Hello! 🎉 Welcome! I'm here to help you with programming, algorithms, data structures, and all things CSE. What would you like to learn?",
        "Hi! 😊 Great to see you! Whether you need help with concepts or coding, I'm all ears. What's on your mind?",
    ],
    "farewell": [
        "Goodbye! 👋 Hope you learned something useful. Feel free to come back anytime. Keep coding! 💻",
        "See you later! 😊 All the best with your studies. Come back soon if you need more help!",
        "Bye! 🚀 Keep practicing and you'll master it. See you next time!",
    ],
    "thanks": [
        "You're very welcome! 😊 Happy to help! Feel free to ask if you have any more questions.",
        "Anytime! 🙌 That's what I'm here for. Anything else you'd like to know?",
        "It's my pleasure! 💚 Glad I could help. Let me know if you need anything else!",
    ]
}

def detect_greeting_type(message: str) -> str | None:
    """Detect if message is a greeting, farewell, or thanks. Returns type or None."""
    msg_lower = message.lower().strip()
    
    for greeting_type, keywords in GREETING_KEYWORDS.items():
        if any(keyword in msg_lower for keyword in keywords):
            return greeting_type
    return None


def get_greeting_response(greeting_type: str) -> str:
    """Get an appropriate greeting response."""
    return random.choice(GREETING_RESPONSES.get(greeting_type, ["Hi there! How can I help? 😊"]))


def get_unrecognized_response(message: str, language_style: str = None) -> str:
    """Return a friendly apology response when the input is not recognized."""
    if language_style is None:
        language_style = detect_language_style(message)

    if language_style == "hinglish":
        return (
            "Arre bhai, maine thoda sa samjha nahi. "
            "Kya aap thoda simple shabdon mein dobara bata sakte ho? "
            "Main CSE topics jaise Python, algorithms, ya databases mein madad kar sakta hoon. 😊"
        )

    return (
        "Sorry, I didn't quite understand that. "
        "Could you please ask again with a clearer CSE-related question? "
        "I can help with programming, algorithms, databases, networks, and more. 😊"
    )


def format_answer_style(response: str, is_answer: bool = True) -> str:
    """
    Format response in a conversational answer-like style.
    Makes responses sound more natural and educational.
    """
    if not is_answer or not response:
        return response
    
    # Add introduction for answers
    if is_answer and len(response) > 100:
        introductions = [
            "Great question! Here's the answer:\n\n",
            "Let me explain this clearly:\n\n",
            "Here's how it works:\n\n",
            "Good one! Here's the detailed explanation:\n\n",
            "Excellent question! Let me break it down for you:\n\n",
        ]
        response = random.choice(introductions) + response
    
    return response


def enhance_response_with_greeting(original_response: str, greeting_type: str | None) -> str:
    """
    If user greeted, add a greeting to the response.
    Otherwise, just return the original response.
    """
    if greeting_type == "greeting":
        greeting = get_greeting_response("greeting")
        # Add greeting then ask their topic
        return greeting + "\n\nWhat topic or concept would you like me to explain?"
    
    elif greeting_type == "farewell":
        return get_greeting_response("farewell")
    
    elif greeting_type == "thanks":
        return get_greeting_response("thanks")
    
    return original_response


def get_builtin_response(message: str) -> str | None:
    msg_lower = message.lower().strip()

    # Greet immediately if the user says hello / bhai / hey
    greeting_type = detect_greeting_type(message)
    if greeting_type == "greeting":
        return get_greeting_response("greeting")
    
    # Check for confusion-related messages FIRST (priority)
    confusion_keywords = ["confuse", "confused", "samajh nahi", "dimag", "understand nahi", "samjh"]
    if any(keyword in msg_lower for keyword in confusion_keywords):
        if "samajh nahi" in msg_lower or "samjh" in msg_lower:
            return BUILTIN_RESPONSES["samajh nahi"][0]
        elif "dimag" in msg_lower:
            return BUILTIN_RESPONSES["dimag"][0]
        else:
            return BUILTIN_RESPONSES["confuse"][0]
    
    # Then check other builtin responses
    for key, responses in BUILTIN_RESPONSES.items():
        if key in msg_lower:
            return random.choice(responses)
    return None


def generate_cse_tutor_response(message: str, language_style: str = None) -> str:
    """
    Generate a CSE tutor response using the new system prompt and language detection.
    
    Args:
        message: User's message
        language_style: Optional language style ('hinglish', 'english', or 'mixed')
        
    Returns:
        Appropriate CSE tutor response
    """
    # Auto-detect language style if not provided
    if language_style is None:
        language_style = detect_language_style(message)
    
    def localize_response(response: str) -> str:
        if language_style == "hinglish":
            return f"Arre bhai, {response}"
        return response

    # Check for non-CSE topics first
    if detect_non_cse_topic(message):
        return get_boundary_response(language_style, is_non_cse=True)
    
    # PRIORITY: Try keyword detection first (most reliable)
    detected_topic = detect_topic_from_keywords(message)
    
    if detected_topic and detected_topic in INTENT_RESPONSES:
        response = random.choice(INTENT_RESPONSES[detected_topic])
        return localize_response(response)

    # FALLBACK: Use ML model if keyword detection didn't work
    intent = predict_intent(message)

    if intent in INTENT_RESPONSES:
        response = random.choice(INTENT_RESPONSES[intent])
        return localize_response(response)
    
    # No specific intent found - return generic CSE prompt
    if language_style == "hinglish":
        return (
            f"Yeh ek interesting CSE topic hai bhai! 🤔 Zyada specific sawaal poochen jaise:\n"
            f"• 'Python mein kaise code likhte hain?'\n"
            f"• 'Binary search ka example de'\n"
            f"• 'Database design kaise karein?'\n\n"
            f"Isse mein tumhe better explanation de paaunga! 😄"
        )
    else:
        return (
            f"That's an interesting CSE topic! 🤔 Please ask more specifically, such as:\n"
            f"• 'How do you write loops in Python?'\n"
            f"• 'Explain the binary search algorithm'\n"
            f"• 'What are database indexes?'\n\n"
            f"I'll be able to provide a much better answer! 😄"
        )



def smart_fallback_response(message: str, api_error: str | None = None) -> str:
    """Generate a contextual response when AI providers are unavailable."""
    if api_error:
        error_text = api_error.lower()
        if "quota" in error_text or "billing" in error_text:
            return (
                "Your AI provider account has no available quota right now, so I'm replying in demo mode. "
                "Add billing or use a different provider key to restore full AI responses."
            )
        return f"AI provider error: {api_error}"

    msg_lower = message.lower()
    if "?" in message:
        return (
            f"That's an interesting question about \"{message[:60]}...\". "
            "To get intelligent AI-powered answers, please configure your API key in settings."
        )
    if any(word in msg_lower for word in ["write", "create", "make", "generate"]):
        return "I'd love to help you create something! Connect an AI API key to unlock full creative capabilities."
    if any(word in msg_lower for word in ["explain", "what is", "how does", "tell me"]):
        return "Great topic! With an API key configured I can give you a detailed explanation. In demo mode I can only offer basic responses."
    return (
        f"Thanks for your message! I received: \"{message[:80]}\". "
        "Configure an OpenAI, Anthropic, or Gemini API key in settings.py to enable full AI responses."
    )


def _extract_http_error(exc: Exception) -> str:
    if isinstance(exc, error.HTTPError):
        try:
            payload = json.loads(exc.read().decode("utf-8"))
            error_data = payload.get("error", {})
            if isinstance(error_data, dict) and error_data.get("message"):
                return error_data["message"]
        except Exception:
            pass
        return f"HTTP {exc.code}"
    return str(exc)


def call_ai_api(messages: list[dict[str, str]]) -> tuple[str | None, str | None]:
    """Try OpenAI first, then Anthropic, then Gemini. Return text or an error message."""
    from django.conf import settings
    last_error = None

    openai_key = getattr(settings, "OPENAI_API_KEY", "")
    if openai_key:
        try:
            payload = json.dumps(
                {
                    "model": getattr(settings, "OPENAI_MODEL", "gpt-4o-mini"),
                    "messages": messages,
                    "max_tokens": 500,
                    "temperature": 0.7,
                }
            ).encode("utf-8")
            req = request.Request(
                "https://api.openai.com/v1/chat/completions",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {openai_key}",
                },
                method="POST",
            )
            with request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"], None
        except Exception as exc:
            error_message = _extract_http_error(exc)
            logger.warning("OpenAI request failed: %s", error_message)
            last_error = error_message

    anthropic_key = getattr(settings, "ANTHROPIC_API_KEY", "")
    if anthropic_key:
        try:
            system_msg = "You are a helpful, friendly AI assistant."
            user_messages = [message for message in messages if message["role"] != "system"]
            payload = json.dumps(
                {
                    "model": "claude-haiku-4-5-20251001",
                    "max_tokens": 500,
                    "system": system_msg,
                    "messages": user_messages,
                }
            ).encode("utf-8")
            req = request.Request(
                "https://api.anthropic.com/v1/messages",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "x-api-key": anthropic_key,
                    "anthropic-version": "2023-06-01",
                },
                method="POST",
            )
            with request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data["content"][0]["text"], None
        except Exception as exc:
            error_message = _extract_http_error(exc)
            logger.warning("Anthropic request failed: %s", error_message)
            last_error = error_message

    gemini_key = getattr(settings, "GEMINI_API_KEY", "")
    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel(getattr(settings, "GEMINI_MODEL", "gemini-1.5-flash"))
            
            # Filter out system message and prepare for Gemini
            user_messages = [msg for msg in messages if msg["role"] != "system"]
            
            if user_messages:
                # Use chat session for conversation
                chat = model.start_chat()
                for i, msg in enumerate(user_messages):
                    if i == len(user_messages) - 1:
                        # Last message - get response
                        response = chat.send_message(msg["content"])
                    else:
                        # Previous messages - add to history
                        chat.send_message(msg["content"])
                return response.text, None
            else:
                return None, "No valid messages to send"
        except Exception as exc:
            error_message = str(exc)
            logger.warning("Gemini request failed: %s", error_message)
            last_error = error_message

    return None, last_error


def index(request):
    """Main chat page."""
    if "session_id" not in request.session:
        request.session["session_id"] = str(uuid.uuid4())
    session_id = request.session["session_id"]
    conversations = Conversation.objects.filter(session_id=session_id).order_by("-created_at")[:20]
    return render(request, "chatbot/index.html", {"conversations": conversations})


def conversation_detail(request, conv_id):
    """Load an existing conversation."""
    session_id = request.session.get("session_id", "")
    conversation = get_object_or_404(Conversation, id=conv_id, session_id=session_id)
    messages = conversation.messages.order_by("timestamp")
    conversations = Conversation.objects.filter(session_id=session_id).order_by("-created_at")[:20]
    return render(
        request,
        "chatbot/index.html",
        {
            "conversation": conversation,
            "messages": messages,
            "conversations": conversations,
            "active_conv_id": conv_id,
        },
    )


@csrf_exempt
@require_http_methods(["POST"])
def send_message(request):
    """Handle sending a message and getting a response."""
    try:
        data = json.loads(request.body)
        user_message = data.get("message", "").strip()
        conv_id = data.get("conversation_id")

        if not user_message:
            return JsonResponse({"error": "Empty message"}, status=400)

        session_id = request.session.get("session_id", str(uuid.uuid4()))
        request.session["session_id"] = session_id

        if conv_id:
            try:
                conversation = Conversation.objects.get(id=conv_id, session_id=session_id)
            except Conversation.DoesNotExist:
                conversation = Conversation.objects.create(session_id=session_id, title=user_message[:50])
        else:
            conversation = Conversation.objects.create(session_id=session_id, title=user_message[:50])

        Message.objects.create(conversation=conversation, role="user", content=user_message)

        history = list(conversation.messages.order_by("timestamp").values("role", "content"))
        language_style = detect_language_style(user_message)
        api_messages = [
            {
                "role": "system",
                "content": get_system_prompt(language_style),
            }
        ]
        for message in history:
            api_messages.append({"role": message["role"], "content": message["content"]})

        greeting_type = detect_greeting_type(user_message)

        # Try to get builtin response first
        builtin = get_builtin_response(user_message)
        if builtin:
            bot_response = builtin
        else:
            # Use the new CSE tutor response generator
            bot_response = generate_cse_tutor_response(user_message)
            # Format response to be more answer-like
            bot_response = format_answer_style(bot_response, is_answer=True)

            # If no specific CSE response found, or if the message is outside CSE scope,
            # fall back to the AI provider for a ChatGPT-style answer.
            should_call_ai = (
                detect_non_cse_topic(user_message)
                or (bot_response and ("interesting CSE topic" in bot_response or "That's an interesting CSE topic" in bot_response))
            )

            ai_response = None
            ai_error = None
            if should_call_ai:
                ai_response, ai_error = call_ai_api(api_messages)
                if ai_response:
                    bot_response = ai_response
                elif ai_error:
                    bot_response = smart_fallback_response(user_message, ai_error)

            # If still no good answer, give a friendly apology response.
            if not bot_response or ("interesting CSE topic" in bot_response and ai_response is None):
                bot_response = get_unrecognized_response(user_message)

        # Enhance response with greeting if user greeted and we do not already have a greeting response
        if greeting_type and not builtin:
            bot_response = enhance_response_with_greeting(bot_response, greeting_type)
        Message.objects.create(conversation=conversation, role="assistant", content=bot_response)

        return JsonResponse(
            {
                "response": bot_response,
                "conversation_id": conversation.id,
                "conversation_title": conversation.title,
            }
        )
    except Exception as exc:
        logger.exception("send_message failed")
        return JsonResponse({"error": str(exc)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def new_conversation(request):
    """Start a new conversation."""
    session_id = request.session.get("session_id", str(uuid.uuid4()))
    request.session["session_id"] = session_id
    conversation = Conversation.objects.create(session_id=session_id, title="New Chat")
    return JsonResponse({"conversation_id": conversation.id})


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_conversation(request, conv_id):
    """Delete a conversation."""
    session_id = request.session.get("session_id", "")
    try:
        conversation = Conversation.objects.get(id=conv_id, session_id=session_id)
        conversation.delete()
        return JsonResponse({"success": True})
    except Conversation.DoesNotExist:
        return JsonResponse({"error": "Not found"}, status=404)


@csrf_exempt
@require_http_methods(["POST"])
def retrain_model(request):
    """Retrain the local ML model from the current training data."""
    model = retrain_ml_model()
    if model is not None:
        return JsonResponse({"success": True, "message": "ML model retrained."})
    return JsonResponse({"success": False, "error": "Model retraining failed."}, status=500)


def get_conversations(request):
    """API endpoint to list conversations."""
    session_id = request.session.get("session_id", "")
    conversations = Conversation.objects.filter(session_id=session_id).order_by("-created_at")[:20]
    data = [
        {"id": conversation.id, "title": conversation.title, "created_at": conversation.created_at.strftime("%b %d")}
        for conversation in conversations
    ]
    return JsonResponse({"conversations": data})
