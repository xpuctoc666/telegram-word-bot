import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN") or "123456:TEST"
# Твоя таймзона — Москва, чтобы 23:00 было 23:00 МСК, а не 00:00
TIMEZONE = os.getenv("TIMEZONE", "Europe/Moscow")

# Игры теперь с 8:00 до 23:00 МСК
ACTIVE_FROM = int(os.getenv("ACTIVE_FROM", "8"))
ACTIVE_TO = int(os.getenv("ACTIVE_TO", "23"))

# Утреннее приветствие + гороскоп в 7:00 МСК
MORNING_TIME = os.getenv("MORNING_TIME", "07:00")
HOROSCOPE_TIME = os.getenv("HOROSCOPE_TIME", "07:00")

QUESTION_INTERVAL_MINUTES = int(os.getenv("QUESTION_INTERVAL_MINUTES", "60"))

# Темы по дням — в КАЖДОМ дне теперь есть нейро-картинки
DAILY_GAMES = {
    0: "dota",   # Понедельник — Дота
    1: "movie",  # Вторник — Кино
    2: "quiz",   # Среда — Квиз
    3: "game",   # Четверг — Игры
    4: "wordle", # Пятница — Слова
    5: "fun",    # Суббота — Фан
    6: "mix"     # Воскресенье — Микс
}

# В каждом пуле обязательно есть что-то с нейросетью и картинками
GAME_POOLS = {
    # Понедельник — Дота: 4 из 6 с картинками/нейро
    "dota": ["dota_image", "dota_item", "dota_emoji", "dota_voice", "dota_replica", "dota_quiz"],
    # Вторник — Кино: 2 постера + эмодзи + музыка
    "movie": ["movie_poster", "emoji_movie", "movie_music", "movie_quote"],
    # Среда — Квиз: добавили нейропостер и крокодила с картинкой
    "quiz": ["quiz", "trivia", "truth", "movie_poster", "crocodile", "math"],
    # Четверг — Игры: эмодзи игры + предмет + постер
    "game": ["emoji_game", "game_emoji_ai", "dota_item", "movie_poster", "game_quiz", "trivia"],
    # Пятница — Слова: крокодил с картинкой + эмодзи
    "wordle": ["wordle", "anagram", "chain", "crocodile", "emoji_game"],
    # Суббота — Фан: почти все с нейрой
    "fun": ["crocodile", "movie_poster", "dota_image", "alias", "emoji_movie", "truth"],
    # Воскресенье — Микс всего (50% с картинками)
    "mix": ["quiz","wordle","dota_image","movie_poster","emoji_movie","emoji_game","dota_emoji","dota_item","dota_voice","crocodile","anagram","chain","truth","alias","math","dota_quiz","game_quiz"]
}

ALL_GAME_TYPES = GAME_POOLS["mix"]

BASE_POINTS = {
    "quiz": 10, "dota_quiz": 10, "game_quiz": 10, "wordle": 15, "anagram": 10, "trivia": 10,
    "chain": 5, "truth": 5, "alias": 12, "crocodile": 12, "emoji_movie": 12, "emoji_game": 12,
    "game_emoji_ai": 12, "dota_emoji": 12, "dota_replica": 10, "dota_voice": 15, "dota_image": 15,
    "dota_item": 15, "movie_poster": 15, "movie_music": 15, "movie_quote": 12, "math": 8,
}

GAME_RULES = {
    "quiz": "🧠 <b>Квиз</b>: вопрос, ответ — одно слово. За каждые 3 неверных открою букву.",
    "dota_quiz": "🎮 <b>Dota-викторина</b>: вопрос про Доту 2.",
    "game_quiz": "🎮 <b>Игровая викторина</b>: вопрос про видеоигры.",
    "wordle": "🟩 <b>Wordle</b>: 5 букв. 🟩 на месте, 🟨 есть но не там, ⬜ нет. 6 попыток!",
    "anagram": "🔀 <b>Анаграмма</b>: буквы перемешаны.",
    "trivia": "🎯 <b>Викторина</b>: 4 варианта А,Б,В,Г.",
    "chain": "⛓ <b>Цепочка</b>: арбуз → зебра → ...",
    "truth": "🤔 <b>Правда/Ложь</b>: голосуй кнопкой.",
    "alias": "🗣️ <b>Алиас</b>: ведущему шепчу слово, он объясняет без однокоренных.",
    "crocodile": "🐊 <b>Крокодил</b>: нейросеть нарисовала загаданное слово. Угадай что на картинке! Без подсказок в тексте.",
    "emoji_movie": "🎬 <b>Фильм по эмодзи</b>: нейронка зашифровала фильм в эмодзи. Думай образами!",
    "emoji_game": "🎮 <b>Игра по эмодзи</b>: эмодзи-ребус про видеоигру.",
    "game_emoji_ai": "🎮 <b>Игра по эмодзи</b>: AI придумывает ребус про игру.",
    "dota_emoji": "🎮 <b>Герой Доты по эмодзи</b>: эмодзи намекают на способности героя.",
    "dota_replica": "🔊 <b>Герой по фразе</b>: чья это реплика? Угадай героя.",
    "dota_voice": "🎙️ <b>Герой по голосу</b>: слушай голосовое с репликой.",
    "dota_image": "🖼️ <b>Герой по арту</b>: нейросеть нарисовала героя. Кто это?",
    "dota_item": "🗡️ <b>Предмет по иконке</b>: нейросеть сгенерила иконку предмета. Угадай предмет!",
    "movie_poster": "🖼️ <b>Фильм по постеру</b>: AI-постер без текста и названия. Угадай фильм по визуалу!",
    "movie_music": "🎵 <b>Фильм по музыке</b>: описание саундтрека + голосовая цитата.",
    "movie_quote": "💬 <b>Фильм по цитате</b>: угадай фильм по фразе.",
    "math": "🧮 <b>Математика</b>: реши на скорость.",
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

AI_PROVIDER = os.getenv("AI_PROVIDER", "pollinations")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

WEB_ADMIN_ENABLED = os.getenv("WEB_ADMIN_ENABLED", "true").lower() == "true"
WEB_ADMIN_PORT = int(os.getenv("WEB_ADMIN_PORT", "8000"))
WEB_ADMIN_TOKEN = os.getenv("WEB_ADMIN_TOKEN", "admin123")

HOROSCOPE_ENABLED = os.getenv("HOROSCOPE_ENABLED", "true").lower() == "true"
HOROSCOPE_TIME = os.getenv("HOROSCOPE_TIME", "07:00")

TTS_ENABLED = os.getenv("TTS_ENABLED", "true").lower() == "true"
TTS_LANG = os.getenv("TTS_LANG", "ru")
