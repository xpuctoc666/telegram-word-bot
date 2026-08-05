import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN") or "123456:TEST"
TIMEZONE = os.getenv("TIMEZONE", "Europe/Berlin")
ACTIVE_FROM = int(os.getenv("ACTIVE_FROM", "7"))
ACTIVE_TO = int(os.getenv("ACTIVE_TO", "23"))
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
    "dota": ["dota_emoji", "dota_replica", "dota_image", "dota_item", "dota_voice", "dota_quiz"],
    "movie": ["emoji_movie", "movie_poster", "movie_music", "movie_quote"],
    "quiz": ["quiz", "trivia", "truth", "math"],
    "game": ["emoji_game", "game_quiz", "game_emoji_ai", "trivia"],
    "wordle": ["wordle", "anagram", "chain"],
    "fun": ["alias", "crocodile", "emoji_movie", "math", "truth"],
    "mix": ["quiz","wordle","anagram","trivia","chain","truth","alias","crocodile","emoji_movie","emoji_game","dota_emoji","dota_replica","dota_image","dota_item","dota_voice","movie_poster","movie_music","math","dota_quiz","game_quiz"]
}

ALL_GAME_TYPES = GAME_POOLS["mix"]

BASE_POINTS = {
    "quiz": 10, "dota_quiz": 10, "game_quiz": 10, "wordle": 15, "anagram": 10, "trivia": 10,
    "chain": 5, "truth": 5, "alias": 12, "crocodile": 12, "emoji_movie": 12, "emoji_game": 12,
    "game_emoji_ai": 12, "dota_emoji": 12, "dota_replica": 10, "dota_voice": 15, "dota_image": 15,
    "dota_item": 15, "movie_poster": 15, "movie_music": 15, "movie_quote": 12, "math": 8,
}

GAME_RULES = {
    "quiz": "🧠 <b>Квиз</b>: вопрос, ответ — одно слово. Пишите в чат. За каждые 3 неверных открою 1 букву. Быстрее = больше очков!",
    "dota_quiz": "🎮 <b>Dota-викторина</b>: вопрос про Доту 2. Ответ — слово. Подсказки каждые 3 сообщения.",
    "game_quiz": "🎮 <b>Игровая викторина</b>: вопрос про видеоигры. Ответ — одно слово.",
    "wordle": "🟩 <b>Wordle</b>: слово 5 букв. 🟩 — на месте, 🟨 — есть но не там, ⬜ — нет. 6 попыток на чат!",
    "anagram": "🔀 <b>Анаграмма</b>: буквы перемешаны. Расшифруй слово.",
    "trivia": "🎯 <b>Викторина</b>: 4 варианта А,Б,В,Г. Пиши букву или слово.",
    "chain": "⛓ <b>Цепочка</b>: я пишу 'арбуз', вам на 'З'. Нельзя повторяться.",
    "truth": "🤔 <b>Правда/Ложь</b>: я кидаю утверждение. Голосуй кнопкой или словом правда/ложь. Итоги через 2 мин.",
    "alias": "🗣️ <b>Алиас</b>: ведущему шепчу слово кнопкой, он объясняет без корня, остальные угадывают.",
    "crocodile": "🐊 <b>Крокодил</b>: картинка от нейронки по слову, угадай слово.",
    "emoji_movie": "🎬 <b>Фильм по эмодзи</b>: угадай фильм по эмодзи. Нейронка генерит бесконечно!",
    "emoji_game": "🎮 <b>Игра по эмодзи</b>: 🧱⛏️=Майнкрафт. Угадай игру!",
    "game_emoji_ai": "🎮 <b>Игра по эмодзи AI</b>: угадай игру, нейронка придумывает.",
    "dota_emoji": "🎮 <b>Герой Доты по эмодзи</b>: 🥩🪝=Пудж. Угадай героя!",
    "dota_replica": "🔊 <b>Герой по фразе</b>: 'Свежее мясо!' — кто?",
    "dota_voice": "🎙️ <b>Герой по голосу</b>: пришлю голосовое с репликой, угадай героя.",
    "dota_image": "🖼️ <b>Герой по картинке</b>: AI-арт героя, угадай кто.",
    "dota_item": "🗡️ <b>Предмет по иконке</b>: AI иконка Blink, Rapier — что это?",
    "movie_poster": "🖼️ <b>Фильм по AI-постеру</b>: нейронка рисует постер, угадай фильм.",
    "movie_music": "🎵 <b>Фильм по музыке</b>: описание саундтрека + голосовая цитата.",
    "movie_quote": "💬 <b>Фильм по цитате</b>: угадай фильм по фразе.",
    "math": "🧮 <b>Математика</b>: реши пример, кто первый — больше очков.",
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
HOROSCOPE_TIME = os.getenv("HOROSCOPE_TIME", "08:00")
HOROSCOPE_WITH_PROFANITY = os.getenv("HOROSCOPE_WITH_PROFANITY", "true").lower() == "true"

TTS_ENABLED = os.getenv("TTS_ENABLED", "true").lower() == "true"
TTS_LANG = os.getenv("TTS_LANG", "ru")
