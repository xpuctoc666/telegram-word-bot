#!/bin/bash
# Full setup v4 - Auto bot, no voice transcription, with TTS voice games, Dota, movies
set -e
echo "🎮 Telegram Word Bot v4 - Auto Games - 1GB RAM Setup"
echo "====================================================="

if [ "$EUID" -ne 0 ]; then
  echo "Run as root: sudo ./setup_vps.sh"
  exit 1
fi

FREE_GB=$(df / | awk 'NR==2 {print $4/1024/1024}')
echo "📦 Free disk: ${FREE_GB}GB"
if (( $(echo "$FREE_GB < 2" | bc -l) )); then
  echo "⚠️ Low space, cleaning..."
  apt clean; apt autoremove -y; journalctl --vacuum-size=100M; rm -rf /tmp/* /var/tmp/*
fi

if ! swapon --show | grep -q "/swapfile"; then
  echo "💾 Creating 1GB SWAP for 1GB RAM..."
  [ -f /swapfile ] && swapoff /swapfile || true
  rm -f /swapfile
  fallocate -l 1G /swapfile
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  grep -q "/swapfile" /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
  echo "SWAP: $(free -h | grep Swap)"
else
  echo "SWAP ok"
fi

echo "📥 Installing deps..."
apt update
apt install -y python3 python3-venv python3-pip git nano htop ffmpeg curl bc

BOT_DIR="/opt/telegram-word-bot"
if [ ! -d "$BOT_DIR" ]; then
  mkdir -p $BOT_DIR
  echo "⚠️ $BOT_DIR created, copy files here or git clone"
  if [ -f "./bot.py" ]; then
    cp -r ./* $BOT_DIR/ 2>/dev/null || true
  fi
fi

cd $BOT_DIR

if [ ! -d "venv" ]; then
  echo "🐍 Creating venv..."
  python3 -m venv venv --without-pip
  curl -sS https://bootstrap.pypa.io/get-pip.py | ./venv/bin/python
fi

source venv/bin/activate
echo "📦 Installing requirements (light, gTTS 5MB, no Whisper)..."
pip install --no-cache-dir -r requirements.txt
pip cache purge || true
apt clean

echo "📊 Size:"
du -sh $BOT_DIR
du -sh $BOT_DIR/venv
df -h /

if [ ! -f ".env" ]; then
  echo ""
  echo "🔑 .env setup"
  read -p "BOT_TOKEN (from @BotFather): " BOT_TOKEN_INPUT
  if [ -z "$BOT_TOKEN_INPUT" ]; then
    echo "No token, copying example"
    cp .env.example .env
  else
    cat > .env <<EOF
BOT_TOKEN=$BOT_TOKEN_INPUT
TIMEZONE=Europe/Berlin
ACTIVE_FROM=7
ACTIVE_TO=23
QUESTION_INTERVAL_MINUTES=60
AI_PROVIDER=pollinations
WEB_ADMIN_ENABLED=true
WEB_ADMIN_PORT=8000
WEB_ADMIN_TOKEN=admin123
HOROSCOPE_ENABLED=true
HOROSCOPE_TIME=08:00
HOROSCOPE_WITH_PROFANITY=true
TTS_ENABLED=true
TTS_LANG=ru
EOF
    echo ".env created"
    read -p "Add OpenAI key for better AI? (y/n): " ADD
    if [ "$ADD" = "y" ]; then
      read -p "OPENAI_API_KEY: " KEY
      [ ! -z "$KEY" ] && echo "OPENAI_API_KEY=$KEY" >> .env && echo "AI_PROVIDER set to openai for better quality"
    fi
  fi
else
  echo ".env exists, skip"
fi

echo "🧪 Test run 5s..."
timeout 5 ./venv/bin/python bot.py || true

echo "🔧 systemd..."
cat > /etc/systemd/system/wordbot.service <<EOF
[Unit]
Description=Telegram Word Bot v4 Auto Dota Movie AI
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$BOT_DIR
Environment="PATH=$BOT_DIR/venv/bin"
ExecStart=$BOT_DIR/venv/bin/python $BOT_DIR/bot.py
Restart=always
RestartSec=15
MemoryMax=800M
MemoryHigh=700M

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable wordbot
systemctl restart wordbot
echo "✅ Done!"
echo "Status: systemctl status wordbot"
echo "Logs: journalctl -u wordbot -f"
echo "Admin: http://YOUR_IP:8000"
echo "Add bot to group, make admin, /start"
