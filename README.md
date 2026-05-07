# NexusAI — Django Chatbot

A beautiful, user-friendly AI chatbot built with Django, HTML, Tailwind CSS, and JavaScript.

## 🚀 Quick Setup

### 1. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 2. Run database migrations
```bash
python manage.py migrate
```

### 3. (Optional) Add API Key for full AI responses

Open `chatbot_project/settings.py` and set your key:

```python
# For OpenAI (GPT-3.5):
OPENAI_API_KEY = 'sk-your-openai-key-here'

# OR for Anthropic (Claude):
ANTHROPIC_API_KEY = 'sk-ant-your-anthropic-key-here'

# OR for Google Gemini:
GEMINI_API_KEY = 'your-gemini-api-key-here'
```

> ✅ **Without an API key**, the chatbot still works with built-in smart responses and a demo fallback mode.

### 4. Start the server
```bash
python manage.py runserver
```

### 5. Open your browser
Visit: **http://127.0.0.1:8000**

---

## 📁 Project Structure

```
chatbot_project/
├── chatbot/
│   ├── templates/chatbot/
│   │   └── index.html          # Main UI (Tailwind CSS + JS)
│   ├── models.py               # Conversation & Message models
│   ├── views.py                # Chat logic & API calls
│   └── urls.py                 # URL routing
├── chatbot_project/
│   ├── settings.py             # Django settings (add API key here)
│   └── urls.py
├── manage.py
├── requirements.txt
└── README.md
```

## ✨ Features

- 💬 Real-time chat interface
- 🗂️ Conversation history (sidebar)
- 🤖 OpenAI GPT-3.5, Anthropic Claude, or Google Gemini support
- 🔄 Demo mode (works without API key)
- 📱 Fully responsive (mobile + desktop)
- 🎨 Modern dark UI with Tailwind CSS
- ⌨️ Enter to send, Shift+Enter for new line
- 💾 SQLite database (zero config)

## 🔧 Supported AI Providers

| Provider   | Model            | Setting Key        |
|------------|------------------|--------------------|
| OpenAI     | gpt-3.5-turbo    | `OPENAI_API_KEY`   |
| Anthropic  | claude-haiku     | `ANTHROPIC_API_KEY`|
| Google     | gemini-1.5-flash | `GEMINI_API_KEY`   |

---

Built with ❤️ using Django + Tailwind CSS
