# Raspberry Pi 4 Installation Guide

Running an LLM locally on a Raspberry Pi 4 is challenging but possible with the right configuration. Expect slower inference times compared to desktops.

## 1. Hardware Requirements
- Raspberry Pi 4 (8GB RAM model is **strongly** recommended).
- 4GB model can work but only with highly quantized (<2B parameter) models and limited context windows.
- Fast MicroSD card or SSD (SSD over USB 3.0 highly recommended for swap and read speeds).
- Adequate cooling (active cooling/fan).

## 2. OS Setup
You MUST install **Raspberry Pi OS 64-bit**. 32-bit OS will not work.

## 3. Install System Dependencies
```bash
sudo apt update
sudo apt install -y python3-pip python3-venv git curl
```

## 4. Install Ollama for ARM64
Ollama supports Linux ARM64:
```bash
curl -fsSL https://ollama.com/install.sh | sh
```
Start the service:
```bash
sudo systemctl enable ollama
sudo systemctl start ollama
```

### Model Recommendation for RP4:
You must use a very small model.
```bash
ollama pull qwen2.5:0.5b
# or
ollama pull tinyllama
```

## 5. Project Setup
```bash
git clone <repository_url>
cd GyanAI
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
*Note: Compiling `faiss-cpu` or `sentence-transformers` might take time on ARM. If pip fails to find pre-built wheels, you may need to install build essentials (`sudo apt install build-essential`).*

## 6. Configuration
In your `.env` file, ensure:
```env
LLM_MODEL=qwen2.5:0.5b
EMBEDDING_MODEL=all-MiniLM-L6-v2
```
*You may also want to reduce `chunk_size` in `config/settings.yaml` to reduce memory pressure during retrieval.*

## 7. Running as a Background Service (systemd)

1. Create a service file: `sudo nano /etc/systemd/system/gyanai.service`
```ini
[Unit]
Description=GyanAI Telegram Bot
After=network.target ollama.service

[Service]
User=pi
WorkingDirectory=/home/pi/GyanAI
ExecStart=/home/pi/GyanAI/venv/bin/python src/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

2. Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable gyanai
sudo systemctl start gyanai
```

3. Check logs:
```bash
sudo journalctl -u gyanai -f
```
