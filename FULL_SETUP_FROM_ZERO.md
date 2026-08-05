# 🎮 Полный гайд v4 — Авто-бот, без команд, с Dota, кино, нейронкой, очками и голосом

Этот гайд — **один файл с нуля** для VPS 1 ГБ ОЗУ / 5 ГБ диска. Бот теперь **полностью автономный**: никаких `/quiz` команд, сам каждый час кидает игры.

---

## Что нового в v4 (по твоим правкам)

- ❌ **Удалил транскрибацию голоса** (SpeechRecognition, Whisper) — жрет место и RAM, плохо работает бесплатно. Теперь легко влезает в 1ГБ/5ГБ.
- ✅ **Оставил угадай по голосу**: бот сам присылает **голосовое сообщение** с репликой героя Доты или цитатой из фильма через бесплатный gTTS (Google TTS, 5МБ, без моделей).
- ✅ **Вопросов по играм теперь бесконечно через нейронку**: 
  - `emoji_game` — угадай игру по эмодзи: 🧱⛏️=Майнкрафт, 🐦🔫=Angry Birds, генерится Pollinations AI
  - `game_quiz`, `dota_quiz` — вопросы про игры и Доту через AI + твои 50 вопросов из `dota_questions.json`
- ✅ **Новые игры с картинками (бесплатно Pollinations Image):**
  - `dota_item` — угадай предмет по иконке (Blink, Rapier, Aghanim) — AI генерит иконку
  - `movie_poster` — угадай фильм по AI-постеру (постер генерится нейронкой)
  - `movie_music` / `movie_quote` — угадай фильм по описанию саундтрека + голосовая цитата
- ✅ **7:00 утра — приветствие с правилами**
  ```
  ☀️ Доброе утро!
  Сегодня тема: DOTA (игры: dota_emoji, dota_replica, dota_image, dota_item, dota_voice)
  Сейчас будет: dota_emoji
  Правила: 🥩🪝=Пудж, угадайте героя...
  Очки: база 12, +5 за <10с, -2 за подсказку
  ```
- ✅ **23:00 — итоги + анонс завтра**
  ```
  🌙 Итоги дня
  Топ за сегодня (квест 10): Вася 12/10 🏆, Петя 7/10
  Общий топ: ...
  Завтра тема: MOVIE (emoji_movie, movie_poster, movie_music)
  Спокойной ночи!
  ```
- ✅ **При добавлении в группу — приветствие**
  Бот пишет кто он, какая тема сегодня, правила, что нужно сделать админом.
- ✅ **Очки за скорость и подсказки**
  Формула в `config.py` BASE_POINTS + бонус: <10с +5, <30с +3, <60с +1, иначе -1. Штраф: -2 за подсказку, -1 за каждые 4 неверных. Минимум 1.
- ✅ **Подсказки в играх**
  - Квиз: открываю букву каждые 3 сообщения, пишу -2 очка
  - Эмодзи/постеры/Дота: каждые 3 попытки даю жанр, год, первую букву, роль
  - Цепочка: буква
- ✅ **Никаких команд для запуска игр** — только `/start /help /top /daily /quest /horoscope /mode` (mode скрытый для админа)

---

## Часть 1: @BotFather (5 минут)

1. Telegram → @BotFather → `/newbot`
   - Имя: `My Game Bot`
   - Юзернейм: `my_game_2025_bot` (уникальный, заканчивается на bot)
   - Получаешь токен `123456:AAH...` — сохрани, это `BOT_TOKEN`

2. `/mybots` → твой бот → `Bot Settings`:
   - `Group Privacy` → **TURN OFF** (обязательно! иначе не видит чат)
   - `Allow Groups` → ON
   - `Description`: `Игровой бот: Dota2, кино по постерам, игры по эмодзи, цепочка, алиас. Авто каждый час 7-23`
   - `About`: `16 игр, AI постеры, голосовые, топ, квест 10/день`
   - `Botpic` → загрузи квадрат 512x512

3. `/setcommands` → выбери бот → вставь:
```
start - запустить / приветствие
help - как работает, очки, подсказки
top - общий топ чата
daily - топ за сегодня
quest - твой квест 10/день
horoscope - личный гороскоп с матами
mode - только для админа
```

Готово.

---

## Часть 2: VPS 1ГБ/5ГБ — подключение и подготовка

### SSH
```bash
ssh root@ТВОЙ_IP
free -h
df -h
```

Если места мало:
```bash
apt clean && apt autoremove -y && journalctl --vacuum-size=100M && rm -rf /tmp/* /var/tmp/*
```

**SWAP 1ГБ обязателен для 1ГБ RAM:**
```bash
swapon --show
# если нет:
fallocate -l 1G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab
free -h
```

### Зависимости (ffmpeg для голоса, git, python)
```bash
apt update && apt upgrade -y
apt install python3 python3-venv python3-pip git nano htop ffmpeg curl bc -y
python3 --version
ffmpeg -version
```

### Клонируем бота
```bash
cd /opt
# Вариант A: с GitHub
git clone https://github.com/ТЫ/telegram-word-bot.git
cd telegram-word-bot

# Вариант B: залил вручную через scp с компа:
# scp -r * root@IP:/opt/telegram-word-bot/
```

### venv и зависимости (экономим место --no-cache-dir)
```bash
cd /opt/telegram-word-bot
python3 -m venv venv --without-pip
curl -sS https://bootstrap.pypa.io/get-pip.py | ./venv/bin/python
source venv/bin/activate
pip install --no-cache-dir -r requirements.txt
# requirements теперь легкий: gTTS 5MB, без Whisper/SpeechRecognition
pip cache purge
deactivate
du -sh . # должно быть ~300-400MB
```

### .env настройка

```bash
cp .env.example .env
nano .env
```

Вставь:
```ini
BOT_TOKEN=123456:AAH_твой_токен
TIMEZONE=Europe/Berlin
ACTIVE_FROM=7
ACTIVE_TO=23
QUESTION_INTERVAL_MINUTES=60

# AI бесплатно без ключа - Pollinations
AI_PROVIDER=pollinations
# Хочешь лучше качество (необязательно):
# OPENAI_API_KEY=sk-proj-...
# GROQ_API_KEY=gsk_...

# Админка
WEB_ADMIN_ENABLED=true
WEB_ADMIN_PORT=8000
WEB_ADMIN_TOKEN=MySecret123

# Гороскоп
HOROSCOPE_ENABLED=true
HOROSCOPE_TIME=08:00
HOROSCOPE_WITH_PROFANITY=true

# Голосовые игры (бот шлет голос, не принимает)
TTS_ENABLED=true
TTS_LANG=ru
```

Сохрани Ctrl+O, Ctrl+X.

**Про голос**: 
- Бот не транскрибирует голоса юзеров (удалили, чтобы бесплатно и легко)
- Бот сам шлет голосовые: реплики Доты, цитаты фильмов через gTTS (Google, бесплатно, без ключа, 5MB)
- Требует ffmpeg (уже поставили)

### Первый тест

```bash
source venv/bin/activate
python bot.py
# должен написать: Bot v4 started. Theme today dota, game dota_emoji...
# Добавь бота в группу, дай админа, напиши /start
# Должен прийти приветственный текст с правилами сегодняшней темы
# Ctrl+C стоп
```

### Автозапуск systemd

```bash
nano /etc/systemd/system/wordbot.service
```

Вставь:
```ini
[Unit]
Description=Telegram Word Bot v4 - Auto Games Dota Movie
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/telegram-word-bot
Environment="PATH=/opt/telegram-word-bot/venv/bin"
ExecStart=/opt/telegram-word-bot/venv/bin/python /opt/telegram-word-bot/bot.py
Restart=always
RestartSec=15
MemoryMax=800M
MemoryHigh=700M

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable wordbot
systemctl start wordbot
systemctl status wordbot
journalctl -u wordbot -f # логи
```

### Веб-админка

http://ТВОЙ_IP:8000 логин любой, пароль `WEB_ADMIN_TOKEN`

Опционально Nginx (жрет +20MB, если место есть):
```bash
apt install nginx -y
nano /etc/nginx/sites-available/wordbot
# server { listen 80; location / { proxy_pass http://127.0.0.1:8000; } }
ln -s /etc/nginx/sites-available/wordbot /etc/nginx/sites-enabled/
rm /etc/nginx/sites-enabled/default
nginx -t && systemctl reload nginx
```

### Бэкапы

```bash
mkdir -p /root/backups
tar czf /root/backups/bot-$(date +%F).tar.gz /opt/telegram-word-bot/data/bot.db /opt/telegram-word-bot/.env
crontab -e
# 0 3 * * * tar czf /root/backups/bot-$(date +\%F).tar.gz /opt/telegram-word-bot/data/bot.db
```

---

## Часть 3: Как работает теперь (для пользователей)

Отправь в группу после добавления:

```
👋 Бот сам каждый час кидает игры 7:00-23:00, без команд!

☀️ В 7:00 — приветствие: какая тема сегодня и правила
🌙 В 23:00 — топ за день и общий топ + анонс завтра

🎮 Темы по дням:
ПН - DOTA (герой по эмодзи 🥩🪝=Пудж, по фразе, по AI картинке, по голосу, предмет по иконке)
ВТ - КИНО (фильм по эмодзи, по AI постеру, по музыке/цитате голосом)
СР - КВИЗ (вопрос-ответ, открывается буква)
ЧТ - ИГРЫ (угадай игру по эмодзи 🧱⛏️=Minecraft, викторина про игры)
ПТ - СЛОВЕСНЫЕ (Wordle, анаграмма, цепочка)
СБ - ФАН (алиас, крокодил AI картинка, правда/ложь)
ВС - МИКС всего

🏆 Очки:
База: квиз 10, дота/кино 12-15, wordle 15, цепочка 5
+5 если <10с, +3 <30с, +1 <60с
-2 за подсказку, -1 за 4 неверных
Минимум 1

💡 Подсказки каждые 3 неверных сообщения
🎯 Квест 10 правильных за день = титул Чемпиона
🔮 /horoscope — личный матовый гороскоп

Команды:
/top - общий топ
/daily - топ сегодня
/quest - твой прогресс
/help - правила
```

Голосовые игры: бот присылает голосовое с репликой `Свежее мясо!` — угадайте героя.

**Удалил**: все команды типа `/quiz /dotaemoji /chain` — теперь только автомат.

---

## Часть 4: Один скрипт установки

В репо есть `setup_vps.sh` — делает всё: swap, зависимости, venv, спрашивает токен, создает .env и systemd.

```bash
chmod +x setup_vps.sh
./setup_vps.sh
```

---

## Готово!

- 16 игр, все через AI (Pollinations бесплатно) + твои базы
- Утром правила, вечером топ+анонс
- Очки за скорость, штрафы за подсказки
- Голосовые игры через gTTS (легко, 5MB)
- Влезает в 1ГБ/5ГБ: ~350MB диска, ~150MB RAM
- Никаких команд для игр, только авто

Логи: `journalctl -u wordbot -f`
