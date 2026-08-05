# 🚀 Подробная инструкция: как запустить бота на VPS (Ubuntu 22.04/24.04)

Этот гайд для твоего собственного VPS. Бот очень легкий.

## 📦 Сколько места занимает бот?

| Что | Размер |
|-----|--------|
| Код + все игры | ~5 MB |
| `questions.json` (13k вопросов, single-word) | ~1.2 MB |
| `questions_full.json` (14.6k всех вопросов) | ~2.5 MB |
| `anagrams.json` (2440 слов) | ~0.2 MB |
| `emoji_puzzles.json` | ~2 KB |
| База SQLite `bot.db` пустая | ~0.1 MB |
| База после месяца активности (100 чатов, 5000 юзеров) | ~10-50 MB |
| Python venv + зависимости | ~150-300 MB |
| **Итого на диске** | **~200-400 MB** |
| ОЗУ при работе | ~80-150 MB |
| CPU | почти 0%, даже на самом дешевом VPS |

**Хватит даже VPS за 2-3€/мес (1 vCPU, 1GB RAM, 15GB SSD) - Hetzner, Timeweb, Reg.ru, FirstVDS.**

---

## 1️⃣ Подготовка VPS

Заходи по SSH:

```bash
ssh root@твой_ip
```

Обнови систему:

```bash
apt update && apt upgrade -y
apt install python3 python3-venv python3-pip git nano htop -y
```

## 2️⃣ Клонируем бота

```bash
cd /opt
git clone https://github.com/твой_репозиторий/telegram-word-bot.git
# или если залил архивом:
# mkdir telegram-word-bot && cd telegram-word-bot
# ...распакуй файлы...

cd telegram-word-bot
ls -la
```

Должны быть файлы: `bot.py`, `requirements.txt`, `.env.example`, `questions.json` и папка `games/`.

## 3️⃣ Создаем виртуальное окружение

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Проверка:

```bash
python -c "import telegram; print('ok')"
```

## 4️⃣ Настраиваем .env

```bash
cp .env.example .env
nano .env
```

Вставь:

```
BOT_TOKEN=1234567890:AAH... твой токен от @BotFather
TIMEZONE=Europe/Berlin
ACTIVE_FROM=7
ACTIVE_TO=23
QUESTION_INTERVAL_MINUTES=60
AI_PROVIDER=pollinations
# Для бесплатного Pollinations ключ не нужен!
# Если хочешь GPT:
# OPENAI_API_KEY=sk-...
# GROQ_API_KEY=gsk_...

WEB_ADMIN_ENABLED=true
WEB_ADMIN_PORT=8000
WEB_ADMIN_TOKEN=придумай_сложный_пароль

HOROSCOPE_ENABLED=true
HOROSCOPE_TIME=08:00
HOROSCOPE_WITH_PROFANITY=true
```

`Ctrl+O` сохранить, `Ctrl+X` выйти.

> **Где взять токен?** @BotFather в Telegram -> /newbot -> скопируй токен. Потом /mybots -> твой бот -> Bot Settings -> Group Privacy -> **TURN OFF**.

## 5️⃣ Первый тестовый запуск

```bash
source venv/bin/activate
python bot.py
```

Должно написать:

```
Bot started. TZ Europe/Berlin, active 7-23...
```

Теперь добавь бота в тестовую группу, дай админку, напиши `/start` - должна прийти игра.

Нажми `Ctrl+C` чтобы остановить.

## 6️⃣ Делаем автозапуск через systemd (чтобы бот жил всегда)

Создай сервис:

```bash
nano /etc/systemd/system/wordbot.service
```

Вставь (замени пути если у тебя другие):

```ini
[Unit]
Description=Telegram Word Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/telegram-word-bot
Environment="PATH=/opt/telegram-word-bot/venv/bin"
ExecStart=/opt/telegram-word-bot/venv/bin/python /opt/telegram-word-bot/bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Включи:

```bash
systemctl daemon-reload
systemctl enable wordbot
systemctl start wordbot
systemctl status wordbot
```

Смотри логи:

```bash
journalctl -u wordbot -f
# или
tail -f /opt/telegram-word-bot/data/bot.log
```

Если что-то не так:

```bash
systemctl restart wordbot
```

## 7️⃣ Веб-админка (топы, чаты, статистика)

Админка уже запущена внутри бота на порту 8000.

Открой в браузере:

```
http://ТВОЙ_IP:8000
```

Логин: любой (например `admin`), пароль: тот что указал в `WEB_ADMIN_TOKEN`.

Хочешь красивый домен + HTTPS? Поставь Nginx:

```bash
apt install nginx -y
nano /etc/nginx/sites-available/wordbot
```

```nginx
server {
    listen 80;
    server_name bot.твойдомен.ru;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
ln -s /etc/nginx/sites-available/wordbot /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
# потом certbot для https
apt install certbot python3-certbot-nginx -y
certbot --nginx -d bot.твойдомен.ru
```

## 8️⃣ Обновление бота

Когда добавишь новые игры или вопросы:

```bash
cd /opt/telegram-word-bot
git pull
source venv/bin/activate
pip install -r requirements.txt
systemctl restart wordbot
```

База `data/bot.db` не удаляется при обновлении.

## 9️⃣ Бэкапы

Бэкапить надо только 2 файла:

```bash
tar czf backup-$(date +%F).tar.gz /opt/telegram-word-bot/data/bot.db /opt/telegram-word-bot/.env /opt/telegram-word-bot/questions*.json
```

Можешь добавить в cron:

```bash
crontab -e
# каждый день в 3 ночи
0 3 * * * tar czf /root/backup-$(date +\%F).tar.gz /opt/telegram-word-bot/data/bot.db
```

## 🔟 Проблемы и решения

**Бот не отвечает в группе**
- Проверь Group Privacy OFF в BotFather
- Дай боту права админа
- В логах `journalctl -u wordbot -f` должно быть `Sent quiz to -100...`

**Бот не шлет каждый час**
- Проверь что в группе написали `/start`
- Проверь время на сервере `date` - должна быть Europe/Berlin
- Проверь `ACTIVE_FROM/TO`

**Pollinations AI не работает (нет интернета на VPS?)**
- В `.env` поставь `AI_PROVIDER=none` - тогда будут только локальные вопросы из базы, без AI. Всё будет работать.

**Гороскоп с матами**
- Включи `HOROSCOPE_WITH_PROFANITY=true`
- В Telegram группе может быть фильтр мата? Отключи в настройках группы.

**Много чатов - не тормозит?**
- SQLite легко держит 100-500 чатов, 10k юзеров. Если >1000 чатов - переходи на Postgres (я могу переписать).

**Бот падает**
- `systemd` сам перезапустит. Смотри логи.

---

## 🧠 Про AI бесплатно

Бот из коробки настроен на **Pollinations** - это бесплатный, без ключей, без лимитов прокси к Llama/Mistral:

- Текст: `https://text.pollinations.ai/твой_промпт`
- Картинки для Крокодила: `https://image.pollinations.ai/prompt/кот cartoon`

Если хочешь лучшее качество:

1. **Groq (бесплатно, быстро)**
   - Иди на groq.com, зарегистрируйся, создай API key
   - В `.env`: `AI_PROVIDER=groq` + `GROQ_API_KEY=gsk_...`
   - Модели Llama3 дают отличные вопросы.

2. **OpenAI**
   - `OPENAI_API_KEY=sk-...`
   - Платно, но дешево: ~0.5$ на 1000 вопросов.

3. **Локально через Ollama** (если у тебя мощный VPS)
   - `curl -fsSL https://ollama.com/install.sh | sh`
   - `ollama run llama3`
   - Проксируешь к OpenAI совместимому API.

Бот сам выберет лучший доступный провайдер.

---

## 📊 Итого

- Диск: 300MB
- ОЗУ: 100MB
- Запуск: 5 минут
- Автозапуск: systemd
- Обновление: git pull + restart
- Админка: http://IP:8000

Хочешь Docker вариант?

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "bot.py"]
```

```bash
docker build -t wordbot .
docker run -d --restart always --env-file .env -p 8000:8000 -v ./data:/app/data wordbot
```

Готово! Пиши если нужен docker-compose с nginx и автодеплоем.
