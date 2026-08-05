#!/bin/bash
# Быстрое обновление файлов бота на VPS 1ГБ/5ГБ
# Использование: ./update.sh  или  bash update.sh

set -e
BOT_DIR="/opt/telegram-word-bot"
cd $BOT_DIR

echo "🛑 Стоп бот..."
systemctl stop wordbot || true

echo "📥 Обновление..."

# Вариант 1: если это git репозиторий
if [ -d ".git" ]; then
  echo "Git pull..."
  git pull
else
  echo "⚠️ Не git. Делаем обновление через wget с этого проекта?"
  echo "Скачай новые файлы вручную или используй rsync/scp с локальной машины"
  echo "Пример с твоей локальной машины:"
  echo "  scp -r /path/to/telegram-word-bot/* root@194.87.199.204:/opt/telegram-word-bot/"
  echo ""
  echo "Или обнови конкретные файлы:"
  echo "  scp bot.py config.py horoscope.py root@IP:/opt/telegram-word-bot/"
fi

echo "📦 Переустанавливаем зависимости если нужно..."
source venv/bin/activate
pip install --no-cache-dir -r requirements.txt -q || true
pip cache purge || true
deactivate

echo "🔧 Перезапуск..."
systemctl daemon-reload
systemctl start wordbot
systemctl status wordbot --no-pager -l | head -20
echo ""
echo "📜 Логи (10 сек):"
timeout 10 journalctl -u wordbot -f || timeout 10 journalctl -u wordbot --no-pager -n 20
echo ""
echo "✅ Готово! Проверь группу /start"
