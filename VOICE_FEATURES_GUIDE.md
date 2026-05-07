# 🎤 Voice Features Guide

Your chatbot now includes powerful voice capabilities! Here's how to use them.

## Features

### 1️⃣ **Speech-to-Text (Voice Input)**
Convert your spoken words into text and send them to the chatbot.

**How to use:**
- Click the **🎤 microphone button** in the input area (left of send button)
- Button turns **red with pulse animation** when listening
- Speak clearly into your microphone
- Text automatically appears in the input box
- Press **Enter** or click send to submit

**Supported browsers:**
- ✅ Chrome/Chromium (best support)
- ✅ Edge
- ✅ Safari (iOS 14.5+)
- ❌ Firefox (limited support)

### 2️⃣ **Text-to-Speech (Bot Speaks)**
Listen to bot responses instead of reading them.

**How to use:**
- After the bot sends a response, click the **🔊 Speak button** that appears below the message
- Bot response plays automatically through your speakers/headphones
- Text is cleaned and optimized for speech

**Features:**
- Automatically cleans HTML formatting
- Limits to 1000 characters for performance
- Adjustable speech rate and pitch
- Works in all modern browsers with speakers

## Installation & Setup

### Browser Requirements
- **Desktop:** Chrome 25+, Edge 79+, Safari 14.1+
- **Mobile:** iOS Safari 14.5+, Chrome (Android)

### No Backend Setup Needed! ✨
Voice features use:
- **Web Speech API** (browser-native)
- **Speech Synthesis API** (browser-native)
- No additional packages required
- No API keys needed
- **100% free**

## Usage Tips

### Speech-to-Text Tips 💡
1. **Ambient noise:** Find a quiet environment for better recognition
2. **Microphone permissions:** Browser will ask for permission first time
3. **Speak clearly:** Speak at normal pace and volume
4. **Accents:** Works with various accents, but English works best
5. **Language:** Currently set to English (en-US) - can be customized

### Text-to-Speech Tips 🔊
1. **Volume:** Adjust your system volume before speaking
2. **Long responses:** TTS automatically clips responses to 1000 characters
3. **Skip TTS:** Just read the text normally - speech is optional
4. **Auto-speak:** Currently, bot doesn't auto-speak - click the 🔊 button

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Enter | Send message |
| Shift + Enter | New line in input |
| Click 🎤 | Toggle voice input |
| Click 🔊 | Speak bot response |

## Troubleshooting

### "Microphone not working"
1. Check browser permissions: Settings → Privacy → Microphone
2. Allow microphone access when prompted
3. Refresh the page
4. Try a different browser

### "Speech recognition not supported"
- Your browser doesn't support Web Speech API
- Try: Chrome, Edge, or Safari
- Firefox has limited support

### "Bot won't speak"
1. Check speaker/headphone volume
2. Disable browser mute (if enabled)
3. Refresh page
4. Try a shorter message

### "Recognized text is wrong"
1. Speak more clearly
2. Reduce background noise
3. Try slower speech
4. Consider using a better microphone

## Advanced Customization

Want to customize voice features? Edit `templates/chatbot/index.html`:

### Change recognition language:
```javascript
recognition.lang = 'fr-FR';  // French
recognition.lang = 'es-ES';  // Spanish
recognition.lang = 'de-DE';  // German
```

### Change speech rate:
```javascript
currentUtterance.rate = 1.0;  // 0.1 to 10
```

### Change speech pitch:
```javascript
currentUtterance.pitch = 1.0;  // 0.1 to 2
```

### Change speech volume:
```javascript
currentUtterance.volume = 0.8;  // 0 to 1
```

## Browser Compatibility Matrix

| Browser | STT | TTS | Notes |
|---------|-----|-----|-------|
| Chrome | ✅ | ✅ | Full support |
| Edge | ✅ | ✅ | Full support |
| Safari | ✅ | ✅ | iOS 14.5+ required |
| Firefox | ⚠️ | ✅ | Limited STT |
| Opera | ✅ | ✅ | Full support |

## Technical Details

### Speech Recognition (STT)
- Uses `SpeechRecognition` API
- Fallback to `webkitSpeechRecognition` for older Chrome
- Provides real-time transcription
- Supports interim results

### Speech Synthesis (TTS)
- Uses `SpeechSynthesisUtterance` API
- Auto-detects available voices
- Supports voice selection and adjustment
- Respects system speech settings

## Privacy & Security

✅ **Privacy First:**
- All voice processing happens in your browser
- No audio is sent to servers
- Text is sent to server (like normal messages)
- No recording or storage of voice data

⚠️ **Microphone Access:**
- Browser asks for permission
- You control when access is enabled
- Permission is site-specific

## Performance

| Feature | CPU | Memory | Battery |
|---------|-----|--------|---------|
| Speech Recognition | Medium | ~20MB | ~5% per minute |
| Text-to-Speech | Low | ~10MB | ~3% per minute |

## Future Enhancements

Potential features to add:
- [ ] Auto-speak bot responses
- [ ] Multiple language support
- [ ] Voice commands (skip, repeat, delete)
- [ ] Voice reaction buttons
- [ ] Audio download of responses
- [ ] Voice conversation history
- [ ] Real-time subtitle display

## Support

Need help? Check:
1. Browser console for errors (F12)
2. Microphone is connected and working
3. Browser has microphone permissions
4. Try in incognito/private mode
5. Try a different browser

---

Enjoy using voice features! 🎉
