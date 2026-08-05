import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN") or "123456:TEST"
TIMEZONE = os.getenv("TIMEZONE", "Europe/Berlin")
ACTIVE_FROM = int(os.getenv("ACTIVE_FROM", "7"))
ACTIVE_TO = int(os.getenv("ACTIVE_TO", "23"))
QUESTION_INTERVAL_MINUTES = int(os.getenv("QUESTION_INTERVAL_MINUTES", "60"))

# Теперь игры выбираются автоматом, без команд
# Ежедневная тема
DAILY_GAMES = {
    0: "dota",           # Понедельник - день Доты
    1: "movie",          # Вторник - день кино (постер, эмодзи, музыка)
    2: "quiz",           # Среда - классический квиз
    3: "game",           # Четверг - день игр (угадай игру по эмодзи, вопросы)
    4: "wordle",         # Пятница - словесные (wordle, анаграмма, цепочка)
    5: "fun",            # Суббота - фан (крокодил, алиас, правда/ложь)
    6: "mix"             # Воскресенье - микс всего
}

# Пулы игр для каждой темы (каждый час бот берет случайную из пула дня)
GAME_POOLS = {
    "dota": ["dota_emoji", "dota_replica", "dota_image", "dota_item", "dota_voice", "dota_quiz"],
    "movie": ["emoji_movie", "movie_poster", "movie_music", "movie_quote"],
    "quiz": ["quiz", "trivia", "truth", "math"],
    "game": ["emoji_game", "game_quiz", "game_emoji_ai", "trivia"],
    "wordle": ["wordle", "anagram", "chain"],
    "fun": ["alias", "crocodile", "emoji_movie", "math", "truth"],
    "mix": ["quiz","wordle","anagram","trivia","chain","truth","alias","crocodile","emoji_movie","emoji_game","dota_emoji","dota_replica","dota_image","dota_item","dota_voice","movie_poster","movie_music","math","dota_quiz","game_quiz"]
}

ALL_GAME_TYPES = GAME_POOLS["mix"]

# Очки за игры (базовые)
BASE_POINTS = {
    "quiz": 10,
    "dota_quiz": 10,
    "game_quiz": 10,
    "wordle": 15,
    "anagram": 10,
    "trivia": 10,
    "chain": 5,
    "truth": 5,
    "alias": 12,
    "crocodile": 12,
    "emoji_movie": 12,
    "emoji_game": 12,
    "game_emoji_ai": 12,
    "dota_emoji": 12,
    "dota_replica": 10,
    "dota_voice": 15,
    "dota_image": 15,
    "dota_item": 15,
    "movie_poster": 15,
    "movie_music": 15,
    "movie_quote": 12,
    "math": 8,
}

GAME_RULES = {
    "quiz": "🧠 <b>Квиз</b>: я задаю вопрос, ответ — одно слово. Пишите ответы в чат. За каждые 3 неверных сообщения я открываю 1 букву. Чем быстрее — тем больше очков!",
    "dota_quiz": "🎮 <b>Dota-викторина</b>: вопрос про Доту 2. Ответ — слово или ник героя. Подсказки каждые 3 сообщения.",
    "game_quiz": "🎮 <b>Игровая викторина</b>: вопрос про видеоигры. Ответ — одно слово. Быстрый ответ = больше очков.",
    "wordle": "🟩 <b>Wordle</b>: угадайте слово из 5 букв. 🟩 — буква на месте, 🟨 — есть но не там, ⬜ — нет. 6 попыток на весь чат!",
    "anagram": "🔀 <b>Анаграмма</b>: я перемешал буквы. Расшифруйте слово. Подсказка: первая буква и длина.",
    "trivia": "🎯 <b>Викторина с вариантами</b>: 4 варианта ответа А,Б,В,Г. Пишите букву или слово.",
    "chain": "⛓ <b>Цепочка слов</b>: я пишу 'арбуз', вам на 'З'. Нельзя повторяться, слово должно начинаться на последнюю букву предыдущего. +5 очков за слово.",
    "truth": "🤔 <b>Правда или Ложь</b>: я кидаю утверждение. Голосуйте кнопками или словами 'правда/ложь'. Через 2 минуты итоги.",
    "alias": "🗣️ <b>Алиас</b>: одному игроку я шепчу слово кнопкой (только он видит). Он объясняет без однокоренных, остальные угадывают. Угадавший +12, ведущий +6.",
    "crocodile": "🐊 <b>Крокодил</b>: я генерю картинку через нейронку по слову, вы угадываете слово по картинке.",
    "emoji_movie": "🎬 <b>Угадай фильм по эмодзи</b>: я кидаю эмодзи, вы угадываете фильм/мульт. Генерится нейронкой, бесконечно! Подсказки каждые 3 попытки.",
    "emoji_game": "🎮 <b>Угадай игру по эмодзи</b>: 🐦🔫 = Angry Birds, 🧱⛏️ = Minecraft. Нейронка придумывает.",
    "game_emoji_ai": "🎮 <b>Игра по эмодзи AI</b>: то же самое, но через Pollinations AI — бесконечно много вариантов.",
    "dota_emoji": "🎮 <b>Герой Доты по эмодзи</b>: 🥩🪝=Пудж, 🧙‍♂️🔥❄️⚡️=Инвокер. Угадай героя!",
    "dota_replica": "🔊 <b>Герой по фразе</b>: я кидаю реплику 'Свежее мясо!', вы угадываете героя.",
    "dota_voice": "🎙️ <b>Герой по голосу</b>: я отправляю голосовое с репликой героя (озвучка через TTS). Угадай героя на слух!",
    "dota_image": "🖼️ <b>Герой по картинке</b>: я генерю AI-арт героя через Pollinations, вы угадываете.",
    "dota_item": "🗡️ <b>Предмет по иконке</b>: я генерю иконку предмета из Доты (Blink, Rapier), вы угадываете что это.",
    "movie_poster": "🖼️ <b>Фильм по AI-постеру</b>: нейронка рисует постер фильма, вы угадываете фильм.",
    "movie_music": "🎵 <b>Фильм по музыке/цитате</b>: я кидаю описание саундтрека + голосовое с известной цитатой через TTS.",
    "movie_quote": "💬 <b>Фильм по цитате</b>: 'Я буду всегда с тобой' — что за фильм?",
    "math": "🧮 <b>Математика на скорость</b>: реши пример, кто первый — больше очков. <10с = +5.",
}

DB_PATH = "data/bot.db"
QUESTIONS_PATH = "questions.json"
QUESTIONS_FULL_PATH = "questions_full.json"
WORDS_PATH = "words_ru.txt"
ANAGRAMS_PATH = "anagrams.json"
EMOJI_PATH = "emoji_puzzles.json"
DOTA_HEROES_PATH = "dota_heroes.json"
DOTA_QUESTIONS_PATH = "dota_questions.json"
GAME_QUESTIONS_PATH = "game_questions.json"

# AI генерация - бесплатно через Pollinations без ключа
AI_PROVIDER = os.getenv("AI_PROVIDER", "pollinations")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Web админка
WEB_ADMIN_ENABLED = os.getenv("WEB_ADMIN_ENABLED", "true").lower() == "true"
WEB_ADMIN_PORT = int(os.getenv("WEB_ADMIN_PORT", "8000"))
WEB_ADMIN_TOKEN = os.getenv("WEB_ADMIN_TOKEN", "admin123")

# Гороскоп
HOROSCOPE_ENABLED = os.getenv("HOROSCOPE_ENABLED", "true").lower() == "true"
HOROSCOPE_TIME = os.getenv("HOROSCOPE_TIME", "08:00")
HOROSCOPE_WITH_PROFANITY = os.getenv("HOROSCOPE_WITH_PROFANITY", "true").lower() == "true"

# TTS для голосовых игр (бесплатно через gTTS)
TTS_ENABLED = os.getenv("TTS_ENABLED", "true").lower() == "true"
TTS_LANG = os.getenv("TTS_LANG", "ru")
