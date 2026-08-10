import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN") or "123456:TEST"
TIMEZONE = os.getenv("TIMEZONE", "Europe/Moscow")

ACTIVE_FROM = int(os.getenv("ACTIVE_FROM", "8"))
ACTIVE_TO = int(os.getenv("ACTIVE_TO", "23"))
MORNING_TIME = os.getenv("MORNING_TIME", "07:00")

QUESTION_INTERVAL_MINUTES = int(os.getenv("QUESTION_INTERVAL_MINUTES", "60"))

DAILY_GAMES = {
    0: "dota",
    1: "movie",
    2: "quiz",
    3: "game",
    4: "wordle",
    5: "fun",
    6: "mix"
}

GAME_POOLS = {
    "dota": ["dota_image", "dota_item", "dota_emoji", "dota_voice", "dota_replica", "dota_quiz"],
    "movie": ["movie_poster", "emoji_movie", "movie_music", "movie_quote"],
    "quiz": ["quiz", "trivia", "truth", "movie_poster", "crocodile", "math"],
    "game": ["emoji_game", "game_emoji_ai", "dota_item", "movie_poster", "game_quiz", "trivia"],
    "wordle": ["wordle", "anagram", "chain", "crocodile", "emoji_game"],
    "fun": ["crocodile", "movie_poster", "dota_image", "alias", "emoji_movie", "truth"],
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
    "crocodile": "🐊 <b>Крокодил</b>: нейросеть нарисовала слово. Угадай что на картинке!",
    "emoji_movie": "🎬 <b>Фильм по эмодзи</b>: эмодзи-ребус.",
    "emoji_game": "🎮 <b>Игра по эмодзи</b>: эмодзи-ребус про игру.",
    "game_emoji_ai": "🎮 <b>Игра по эмодзи</b>: AI ребус.",
    "dota_emoji": "🎮 <b>Герой Доты по эмодзи</b>: эмодзи про героя.",
    "dota_replica": "🔊 <b>Герой по фразе</b>: чья фраза?",
    "dota_voice": "🎙️ <b>Герой по голосу</b>: слушай голосовое.",
    "dota_image": "🖼️ <b>Герой по арту</b>: нейросеть нарисовала героя.",
    "dota_item": "🗡️ <b>Предмет по иконке</b>: нейросеть сгенерила иконку.",
    "movie_poster": "🖼️ <b>Фильм по постеру</b>: AI-постер без названия.",
    "movie_music": "🎵 <b>Фильм по музыке</b>: описание саундтрека + цитата.",
    "movie_quote": "💬 <b>Фильм по цитате</b>: угадай фильм.",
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

# HuggingFace для картинок — 30к бесплатно, фоллбек Pollinations
HF_TOKEN = os.getenv("HF_TOKEN", "")
HF_MODEL = os.getenv("HF_MODEL", "stabilityai/stable-diffusion-xl-base-1.0")
# Можно задать разные модели для разных типов
HF_MODEL_ITEM = os.getenv("HF_MODEL_ITEM", "stabilityai/stable-diffusion-xl-base-1.0")
HF_MODEL_POSTER = os.getenv("HF_MODEL_POSTER", "stabilityai/stable-diffusion-xl-base-1.0")

WEB_ADMIN_ENABLED = os.getenv("WEB_ADMIN_ENABLED", "false").lower() == "true"
WEB_ADMIN_PORT = int(os.getenv("WEB_ADMIN_PORT", "8000"))
WEB_ADMIN_TOKEN = os.getenv("WEB_ADMIN_TOKEN", "admin123")

# Гороскоп полностью отключен
HOROSCOPE_ENABLED = False
HOROSCOPE_TIME = os.getenv("HOROSCOPE_TIME", "09:00")

TTS_ENABLED = os.getenv("TTS_ENABLED", "true").lower() == "true"
TTS_LANG = os.getenv("TTS_LANG", "ru")
