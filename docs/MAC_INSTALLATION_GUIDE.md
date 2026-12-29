# macOS Installation Guide

GyanAI runs excellently on macOS, particularly on Apple Silicon (M1/M2/M3) devices due to unified memory architecture, which accelerates LLM inference significantly.

## 1. System Requirements
- macOS 12 Monterey or newer.
- Minimum 8GB RAM (16GB+ recommended if running 7B+ parameter models).
- Homebrew installed.

## 2. Python Setup
If you don't have Python 3.11+, install it via Homebrew:
```bash
brew install python@3.11
```

## 3. Ollama Installation
Ollama provides native Apple Silicon GPU acceleration (Metal).
1. Download Ollama for macOS from [ollama.com](https://ollama.com).
2. Install the application and run it.
3. Open a terminal and download a recommended model:
   - *For 8GB Macs:* `ollama pull qwen2.5:1.5b` or `ollama pull gemma:2b`
   - *For 16GB+ Macs:* `ollama pull llama3:8b` or `ollama pull qwen2.5:7b`

## 4. Project Setup
```bash
git clone <repository_url>
cd GyanAI
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 5. Configuration
Configure `.env` as specified in the `README.md`. 
Ensure your `LLM_MODEL` in `.env` matches the model you pulled via Ollama.

## 6. Running as a Background Service (launchd)
To keep the bot running continuously:

1. Create a file `~/Library/LaunchAgents/com.gyanai.bot.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.gyanai.bot</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/GyanAI/venv/bin/python</string>
        <string>/path/to/GyanAI/src/main.py</string>
    </array>
    <key>WorkingDirectory</key>
    <string>/path/to/GyanAI</string>
    <key>StandardOutPath</key>
    <string>/path/to/GyanAI/logs/stdout.log</string>
    <key>StandardErrorPath</key>
    <string>/path/to/GyanAI/logs/stderr.log</string>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
```

*(Remember to replace `/path/to/GyanAI` with your actual absolute path).*

2. Load and start the service:
```bash
launchctl load ~/Library/LaunchAgents/com.gyanai.bot.plist
launchctl start com.gyanai.bot
```
