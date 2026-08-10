import logging
import json
import random
import pytz
import threading
import os
import tempfile
import subprocess
from datetime import datetime, date, time as dtime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from telegram.constants import ParseMode

import config
import database

from games.quiz import QuizGame, get_categories
from games.wordle import WordleGame
from games.anagram import AnagramGame
from games.trivia import TriviaGame
from games.chain import ChainGame
from games.truth_lie import TruthLieGame
from games.alias import AliasGame
from games.crocodile import CrocodileGame
from games.emoji_game import EmojiGame
from games.game_emoji import GameEmojiGame
from games.movie import MoviePosterGame, MovieMusicGame, MovieQuoteGame
from games.item import DotaItemGame
from games.dota import DotaEmojiGame, DotaReplicaGame, DotaImageGame, DotaVoiceGame, pick_hero
from games.math_game import MathGame
from games.base import mask_word

from ai_generator import generate_question
from horoscope import generate_funny_horoscope_for_user, build_morning_horoscope_message
from tts_generator import text_to_speech_file, cleanup_file
from question_filter import is_too_easy
from image_generator import generate_image_with_fallback, get_detailed_prompt

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)
tz = pytz.timezone(config.TIMEZONE)

# === HELPERS ===

def is_active_hours() -> bool:
    return config.ACTIVE_FROM <= datetime.now(tz).hour < config.ACTIVE_TO

def get_today_theme() -> str:
    weekday = datetime.now(tz).weekday()
    return config.DAILY_GAMES.get(weekday, "mix")

def get_today_game_type(chat_mode: str = "auto") -> str:
    if chat_mode != "auto" and chat_mode in config.ALL_GAME_TYPES:
        return chat_mode
    theme = get_today_theme()
    pool = config.GAME_POOLS.get(theme, config.GAME_POOLS["mix"])
    return random.choice(pool)

def get_tomorrow_theme() -> str:
    tomorrow = datetime.now(tz).weekday()
    tomorrow = (tomorrow + 1) % 7
    return config.DAILY_GAMES.get(tomorrow, "mix")

def get_tomorrow_game_type() -> str:
    theme = get_tomorrow_theme()
    pool = config.GAME_POOLS.get(theme, config.GAME_POOLS["mix"])
    return random.choice(pool)

def get_game_rules_text(gtype: str) -> str:
    return config.GAME_RULES.get(gtype, "Правила: угадай ответ в чате!")

def calc_points(gtype: str, elapsed_seconds: float, hints_used: int, attempts: int) -> int:
    base = config.BASE_POINTS.get(gtype, 10)
    # скорость
    if elapsed_seconds < 10:
        bonus = 5
    elif elapsed_seconds < 30:
        bonus = 3
    elif elapsed_seconds < 60:
        bonus = 1
    elif elapsed_seconds < 120:
        bonus = 0
    else:
        bonus = -1
    penalty_hints = hints_used * 2
    penalty_attempts = min(attempts // 4, 3)
    total = base + bonus - penalty_hints - penalty_attempts
    return max(1, int(total))

# Антиспам: 10 секунд после неправильного ответа
import time as _time
COOLDOWN_SECONDS = 10
wrong_cooldown: dict[tuple[int,int], float] = {}

def check_cooldown(chat_id: int, user_id: int) -> float:
    key = (chat_id, user_id)
    last = wrong_cooldown.get(key, 0)
    now = _time.time()
    diff = now - last
    if diff < COOLDOWN_SECONDS:
        return COOLDOWN_SECONDS - diff
    return 0

def set_cooldown(chat_id: int, user_id: int):
    wrong_cooldown[(chat_id, user_id)] = _time.time()

def clear_cooldown(chat_id: int, user_id: int):
    wrong_cooldown.pop((chat_id, user_id), None)

def reconstruct_game(row):
    gtype = row["type"]
    answer = row["answer"]
    question = row["question"]
    attempts = row["attempts"]
    extra = json.loads(row["extra_data"] or "{}")
    revealed = json.loads(row["revealed"] or "[]")
    
    if gtype in ["quiz","dota_quiz","game_quiz","hangman"]:
        q_obj = {"question": question, "answer": answer, "category": row["category"]}
        game = QuizGame(q_obj, revealed=revealed)
        game.attempts = attempts
        game.hints_used = len(revealed)
        return game
    elif gtype == "wordle":
        game = WordleGame(answer=answer)
        game.attempts = attempts
        game.history = extra.get("history", [])
        game.hints_used = extra.get("hints_used", 0)
        return game
    elif gtype == "anagram":
        game = AnagramGame(answer=answer)
        game.attempts = attempts
        game.scrambled = extra.get("scrambled", game.scrambled)
        game.hints_used = extra.get("hints_used", 0)
        return game
    elif gtype == "trivia":
        q_obj = {"question": question, "answer": answer, "category": row["category"]}
        game = TriviaGame(question_obj=q_obj)
        game.options = extra.get("options", game.options)
        game.correct_index = extra.get("correct_index", 0)
        game.attempts = attempts
        game.hints_used = extra.get("hints_used", 0)
        return game
    elif gtype == "chain":
        game = ChainGame(start_word=extra.get("last_word", answer), used=extra.get("used", []))
        game.last_word = extra.get("last_word", answer)
        game.last_letter = extra.get("last_letter", "а")
        game.used = set(extra.get("used", [game.last_word]))
        game.attempts = attempts
        return game
    elif gtype == "truth":
        obj = {"statement": question, "is_true": extra.get("is_true", True), "explanation": extra.get("explanation","")}
        game = TruthLieGame(obj)
        game.votes = extra.get("votes", {"true":[],"false":[]})
        game.attempts = attempts
        return game
    elif gtype == "alias":
        game = AliasGame(word=answer, explainer_id=extra.get("explainer_id"), explainer_name=extra.get("explainer_name"))
        game.attempts = attempts
        return game
    elif gtype == "crocodile":
        game = CrocodileGame(word=answer)
        game.attempts = attempts
        game.hints_used = extra.get("hints_used", 0)
        return game
    elif gtype in ["emoji_movie","emoji_game","game_emoji_ai","emoji"]:
        # сохраняем совместимость
        puzzle = {"emojis": question, "answer": answer, "hint": extra.get("hint","")}
        if "game" in gtype:
            game = GameEmojiGame(data=puzzle)
        else:
            game = EmojiGame(puzzle=puzzle)
        game.attempts = attempts
        game.hints_used = extra.get("hints_used", 0)
        return game
    elif gtype == "dota_emoji":
        hero_data = extra.get("hero_data")
        game = DotaEmojiGame(hero=hero_data)
        game.attempts = attempts
        game.hints_used = extra.get("hints_used", 0)
        return game
    elif gtype == "dota_replica":
        hero_data = extra.get("hero_data")
        game = DotaReplicaGame(hero=hero_data)
        game.attempts = attempts
        game.hints_used = extra.get("hints_used", 0)
        return game
    elif gtype == "dota_image":
        hero_data = extra.get("hero_data")
        game = DotaImageGame(hero=hero_data)
        game.attempts = attempts
        game.hints_used = extra.get("hints_used", 0)
        return game
    elif gtype == "dota_item":
        from games.item import DotaItemGame as ItemCls
        # данные храним в extra
        hero_data = extra.get("item_data")
        game = ItemCls(data=hero_data)
        game.attempts = attempts
        game.hints_used = extra.get("hints_used", 0)
        return game
    elif gtype == "dota_voice":
        hero_data = extra.get("hero_data")
        game = DotaVoiceGame(hero=hero_data)
        game.attempts = attempts
        game.hints_used = extra.get("hints_used", 0)
        return game
    elif gtype == "movie_poster":
        game = MoviePosterGame(data=extra.get("movie_data"))
        game.attempts = attempts
        game.hints_used = extra.get("hints_used", 0)
        return game
    elif gtype == "movie_music":
        game = MovieMusicGame(data=extra.get("movie_data"))
        game.attempts = attempts
        game.hints_used = extra.get("hints_used", 0)
        return game
    elif gtype == "movie_quote":
        game = MovieQuoteGame(data=extra.get("movie_data"))
        game.attempts = attempts
        game.hints_used = extra.get("hints_used", 0)
        return game
    elif gtype == "math":
        game = MathGame()
        game.question = question
        game.answer = answer
        game.attempts = attempts
        return game
    return None

def build_new_game(chat_id: int, forced_type: str = None, attempt: int = 0):
    chat = database.get_chat(chat_id)
    mode = chat["game_mode"] if chat else "auto"
    gtype = forced_type or get_today_game_type(mode)
    extra_data = {}
    question_text = ""
    answer = ""
    category = "общее"

    # 70% через AI для разнообразия (бесплатно Pollinations)
    use_ai = random.random() < 0.7

    if gtype in ["quiz","dota_quiz","game_quiz","hangman"]:
        # Пытаемся уникальную, до 10 попыток
        for _ in range(10):
            if gtype == "dota_quiz":
                try:
                    with open(config.DOTA_QUESTIONS_PATH, "r", encoding="utf-8") as f:
                        qs = json.load(f)
                    # фильтруем уже использованные
                    recent = database.get_recent_answers(chat_id, 80)
                    pool = [q for q in qs if q["answer"].lower() not in recent]
                    if not pool:
                        pool = qs
                    qobj = random.choice(pool)
                    game_instance = QuizGame(qobj)
                    question_text = game_instance.question
                    answer = game_instance.answer
                    category = "dota2"
                    start_text = f"🎮 <b>DOTA 2 ВИКТОРИНА</b>\n{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
                except:
                    q = QuizGame.pick_random("dota2")
                    game_instance = QuizGame(q)
                    question_text = game_instance.question
                    answer = game_instance.answer
                    category = "dota2"
                    start_text = f"🎮 <b>DOTA 2</b>\n{game_instance.start_text()}"
            elif gtype == "game_quiz":
                try:
                    with open(config.GAME_QUESTIONS_PATH, "r", encoding="utf-8") as f:
                        qs = json.load(f)
                    recent = database.get_recent_answers(chat_id, 80)
                    pool = [q for q in qs if q["answer"].lower() not in recent]
                    if not pool:
                        pool = qs
                    qobj = random.choice(pool)
                    game_instance = QuizGame(qobj)
                    question_text = game_instance.question
                    answer = game_instance.answer
                    category = "игры"
                    start_text = f"🎮 <b>ИГРОВАЯ ВИКТОРИНА</b>\n{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
                except:
                    q = QuizGame.pick_random("игры")
                    game_instance = QuizGame(q)
                    question_text = game_instance.question
                    answer = game_instance.answer
                    category = "игры"
                    start_text = f"🎮 {game_instance.start_text()}"
            else:
                if use_ai:
                    try:
                        cat_choice = random.choice(["общее","география","кино","dota2","игры","наука"])
                        ai_q = generate_question(cat_choice)
                        # проверка на дубль
                        if not database.is_recent_duplicate(chat_id, ai_q["question"], ai_q["answer"]):
                            game_instance = QuizGame(ai_q)
                            question_text = game_instance.question
                            answer = game_instance.answer
                            category = game_instance.category
                            start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text('quiz')}"
                            break
                    except Exception as e:
                        logger.error(f"AI quiz fail {e}")
                # фоллбек с проверкой дублей
                recent = database.get_recent_answers(chat_id, 80)
                for _t in range(15):
                    q = QuizGame.pick_random()
                    if q["answer"].lower() not in recent:
                        game_instance = QuizGame(q)
                        question_text = game_instance.question
                        answer = game_instance.answer
                        category = game_instance.category
                        start_text = game_instance.start_text()
                        break
                else:
                    q = QuizGame.pick_random()
                    game_instance = QuizGame(q)
                    question_text = game_instance.question
                    answer = game_instance.answer
                    category = game_instance.category
                    start_text = game_instance.start_text()
            # если дошли и вопрос не дубликат — выходим из внешнего цикла попыток
            if question_text and not database.is_recent_duplicate(chat_id, question_text, answer):
                break
        else:
            # если после 10 попыток все равно дубликат, берем как есть
            pass
        if gtype == "dota_quiz":
            try:
                with open(config.DOTA_QUESTIONS_PATH, "r", encoding="utf-8") as f:
                    qs = json.load(f)
                qobj = random.choice(qs)
                game_instance = QuizGame(qobj)
                question_text = game_instance.question
                answer = game_instance.answer
                category = "dota2"
                start_text = f"🎮 <b>DOTA 2 ВИКТОРИНА</b>\n{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
            except:
                q = QuizGame.pick_random("dota2")
                game_instance = QuizGame(q)
                question_text = game_instance.question
                answer = game_instance.answer
                category = "dota2"
                start_text = f"🎮 <b>DOTA 2</b>\n{game_instance.start_text()}"
        elif gtype == "game_quiz":
            try:
                with open(config.GAME_QUESTIONS_PATH, "r", encoding="utf-8") as f:
                    qs = json.load(f)
                qobj = random.choice(qs)
                game_instance = QuizGame(qobj)
                question_text = game_instance.question
                answer = game_instance.answer
                category = "игры"
                start_text = f"🎮 <b>ИГРОВАЯ ВИКТОРИНА</b>\n{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
            except:
                q = QuizGame.pick_random("игры")
                game_instance = QuizGame(q)
                question_text = game_instance.question
                answer = game_instance.answer
                category = "игры"
                start_text = f"🎮 {game_instance.start_text()}"
        else:
            # обычный квиз с AI
            if use_ai:
                try:
                    cat_choice = random.choice(["общее","география","кино","dota2","игры","наука"])
                    ai_q = generate_question(cat_choice)
                    game_instance = QuizGame(ai_q)
                    question_text = game_instance.question
                    answer = game_instance.answer
                    category = game_instance.category
                    start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text('quiz')}"
                except Exception as e:
                    logger.error(f"AI quiz fail {e}")
                    q = QuizGame.pick_random()
                    game_instance = QuizGame(q)
                    question_text = game_instance.question
                    answer = game_instance.answer
                    category = game_instance.category
                    start_text = game_instance.start_text()
            else:
                q = QuizGame.pick_random()
                game_instance = QuizGame(q)
                question_text = game_instance.question
                answer = game_instance.answer
                category = game_instance.category
                start_text = game_instance.start_text()

    elif gtype == "wordle":
        game_instance = WordleGame()
        question_text = f"WORDLE {len(game_instance.answer)}"
        answer = game_instance.answer
        category = "wordle"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"history": [], "hints_used": 0}

    elif gtype == "anagram":
        try:
            with open(config.ANAGRAMS_PATH, "r", encoding="utf-8") as f:
                an_data = json.load(f)
                word = random.choice(an_data["words"])
        except:
            word = None
        game_instance = AnagramGame(answer=word)
        question_text = f"Анаграмма {game_instance.scrambled}"
        answer = game_instance.answer
        category = "анаграмма"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"scrambled": game_instance.scrambled, "hints_used": 0}

    elif gtype == "trivia":
        game_instance = TriviaGame()
        question_text = game_instance.question
        answer = game_instance.answer
        category = game_instance.category
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"options": game_instance.options, "correct_index": game_instance.correct_index, "hints_used": 0}

    elif gtype == "chain":
        game_instance = ChainGame()
        question_text = game_instance.last_word
        answer = game_instance.last_word
        category = "chain"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"last_word": game_instance.last_word, "last_letter": game_instance.last_letter, "used": list(game_instance.used)}

    elif gtype == "truth":
        game_instance = TruthLieGame()
        question_text = game_instance.statement
        answer = "правда" if game_instance.is_true else "ложь"
        category = "правда/ложь"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"is_true": game_instance.is_true, "explanation": game_instance.explanation, "votes": game_instance.votes}

    elif gtype == "alias":
        from ai_generator import generate_alias_word
        word = generate_alias_word(category=random.choice(["общее","dota2","игры"]))
        game_instance = AliasGame(word=word, explainer_id=0, explainer_name="Бот")
        question_text = f"АЛИАС {word}"
        answer = game_instance.word
        category = "alias"
        # выбираем ведущего потом в send функции
        start_text = f"🗣️ <b>АЛИАС</b>\nСлово: <b>{word.upper()}</b> будет у ведущего.\n{get_game_rules_text(gtype)}"
        extra_data = {"explainer_id": 0, "explainer_name": "Бот"}

    elif gtype == "crocodile":
        game_instance = CrocodileGame()
        question_text = f"КРОКОДИЛ {game_instance.word}"
        answer = game_instance.word
        category = "крокодил"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"image_url": game_instance.image_url, "hints_used": 0}

    elif gtype == "emoji_movie":
        from ai_generator import generate_emoji_movie_puzzle
        puzzle = generate_emoji_movie_puzzle() if use_ai else None
        if not puzzle:
            try:
                with open(config.EMOJI_PATH, "r", encoding="utf-8") as f:
                    puzzle = random.choice(json.load(f))
            except:
                puzzle = {"emojis":"🦁👑","answer":"король лев","hint":"мульт"}
        game_instance = EmojiGame(puzzle=puzzle)
        question_text = game_instance.emojis
        answer = game_instance.answer
        category = "эмодзи-фильмы"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"hint": game_instance.hint, "hints_used": 0}

    elif gtype in ["emoji_game","game_emoji_ai"]:
        from ai_generator import generate_emoji_game_puzzle
        puzzle = generate_emoji_game_puzzle() if use_ai else None
        if not puzzle:
            puzzle = {"emojis":"🧱⛏️","answer":"майнкрафт","hint":"кубы"}
        game_instance = GameEmojiGame(data=puzzle)
        question_text = game_instance.emojis
        answer = game_instance.answer
        category = "эмодзи-игры"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"hint": game_instance.hint, "hints_used": 0}

    elif gtype == "dota_emoji":
        from ai_generator import generate_dota_emoji_puzzle
        hero_data = generate_dota_emoji_puzzle() if use_ai else pick_hero()
        game_instance = DotaEmojiGame(hero=hero_data)
        question_text = game_instance.emojis
        answer = game_instance.answer
        category = "dota_emoji"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"hero_data": game_instance.hero, "hints_used": 0}

    elif gtype == "dota_replica":
        from ai_generator import generate_dota_replica_puzzle
        hero_data = generate_dota_replica_puzzle() if use_ai else pick_hero()
        game_instance = DotaReplicaGame(hero=hero_data)
        question_text = game_instance.replica
        answer = game_instance.answer
        category = "dota_replica"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"hero_data": game_instance.hero, "hints_used": 0}

    elif gtype == "dota_voice":
        hero_data = pick_hero()
        game_instance = DotaVoiceGame(hero=hero_data)
        question_text = f"VOICE {game_instance.hero['localized']}"
        answer = game_instance.answer
        category = "dota_voice"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}\nСейчас пришлю голосовое..."
        extra_data = {"hero_data": game_instance.hero, "replica": game_instance.replica, "hints_used": 0}

    elif gtype == "dota_image":
        hero_data = pick_hero()
        game_instance = DotaImageGame(hero=hero_data)
        question_text = f"DOTA IMAGE {game_instance.hero['localized']}"
        answer = game_instance.answer
        category = "dota_image"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"hero_data": game_instance.hero, "image_url": game_instance.image_url, "hints_used": 0}

    elif gtype == "dota_item":
        from ai_generator import generate_item_data
        item_data = generate_item_data("dota")
        from games.item import DotaItemGame as ItemG
        game_instance = ItemG(data=item_data)
        question_text = f"ITEM {game_instance.answer}"
        answer = game_instance.answer
        category = "dota_item"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"item_data": game_instance.data, "image_url": game_instance.image_url, "hints_used": 0}

    elif gtype == "movie_poster":
        from ai_generator import generate_movie_poster_data
        movie_data = generate_movie_poster_data() if use_ai else {"answer":"Титаник","hint":"корабль","genre":"драма","year":"1997","poster_prompt":"titanic movie poster"}
        game_instance = MoviePosterGame(data=movie_data)
        question_text = f"POSTER {game_instance.answer}"
        answer = game_instance.answer
        category = "movie_poster"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"movie_data": game_instance.data, "image_url": game_instance.image_url, "hints_used": 0}

    elif gtype == "movie_music":
        from ai_generator import generate_movie_music_data
        movie_data = generate_movie_music_data() if use_ai else {"answer":"Интерстеллар","hint":"космос, Циммер","quote":"Любовь трансцендирует","music_desc":"орган"}
        game_instance = MovieMusicGame(data=movie_data)
        question_text = f"MUSIC {game_instance.answer}"
        answer = game_instance.answer
        category = "movie_music"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"movie_data": game_instance.data, "hints_used": 0}

    elif gtype == "movie_quote":
        from ai_generator import generate_movie_music_data
        movie_data = generate_movie_music_data() if use_ai else {"answer":"Титаник","quote":"Я король мира!","hint":"корабль"}
        from games.movie import MovieQuoteGame
        game_instance = MovieQuoteGame(data=movie_data)
        question_text = f"QUOTE {game_instance.answer}"
        answer = game_instance.answer
        category = "movie_quote"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"
        extra_data = {"movie_data": game_instance.data, "hints_used": 0}

    elif gtype == "math":
        lvl = random.choice([1,1,2])
        game_instance = MathGame(difficulty=lvl)
        question_text = game_instance.question
        answer = game_instance.answer
        category = "математика"
        start_text = f"{game_instance.start_text()}\n\n{get_game_rules_text(gtype)}"

    else:
        q = QuizGame.pick_random()
        game_instance = QuizGame(q)
        gtype = "quiz"
        question_text = game_instance.question
        answer = game_instance.answer
        category = game_instance.category
        start_text = game_instance.start_text()

    # Анти-повтор и анти-легкость: если такой вопрос/ответ уже был или слишком легкий — регенерим
    if attempt < 12 and question_text and answer:
        if database.is_recent_duplicate(chat_id, question_text, answer) or is_too_easy(question_text, answer):
            if is_too_easy(question_text, answer):
                logger.info(f"Too easy detected q={question_text[:40]} ans={answer}, retry {attempt}")
            else:
                logger.info(f"Duplicate detected game={gtype} ans={answer} q={question_text[:40]} in chat {chat_id}, retry {attempt}")
            return build_new_game(chat_id, forced_type, attempt+1)

    database.save_game(chat_id, gtype, question_text, answer, category, None, extra_data)
    database.add_recent_question(chat_id, question_text, answer, gtype)
    return gtype, start_text, answer, extra_data

# === Команды (только инфо, без запуска игр) ===

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.type == "private":
        await update.message.reply_text(
            "Привет! Я бот для групп 🎮\n\n"
            "Добавь меня в группу, сделай админом, напиши /start в группе\n\n"
            "Я сам каждый час присылаю игры (7:00-23:00):\n"
            "• Квиз, Dota2, кино по постерам, игры по эмодзи\n"
            "• Wordle, Цепочка, Правда/Ложь, Алиас и др.\n"
            "• Утром правила, вечером топ\n"
            "• Очки за скорость\n\n"
            "Команды: /help /top /daily /quest",
            parse_mode=ParseMode.HTML
        )
        return
    else:
        # СТРОГО 1 раз — /start больше никогда не запускает игру, только таймер
        existing_chat = database.get_chat(chat.id)

        if existing_chat and existing_chat["is_active"]:
            existing_game = database.get_game(chat.id)
            next_text = "через час автоматически"
            if existing_game:
                try:
                    started = datetime.fromisoformat(existing_game["started_at"])
                    if started.tzinfo is None:
                        started = tz.localize(started)
                    next_time = started + __import__('datetime').timedelta(minutes=config.QUESTION_INTERVAL_MINUTES)
                    now = datetime.now(tz)
                    delta = (next_time - now).total_seconds()
                    if delta > 0:
                        mins = int(delta // 60) + 1
                        next_text = f"примерно через {mins} мин"
                    else:
                        next_text = "скоро"
                except:
                    pass
                await update.message.reply_text(
                    f"✅ Чат <b>{chat.title}</b> уже подключен!\n\n"
                    f"Сейчас идет: <b>{existing_game['type']}</b>\n"
                    f"Следующая {next_text} по таймеру.\n"
                    f"/start больше не запускает игры — только авто каждый час.\n"
                    f"Топ: /top • Помощь: /help",
                    parse_mode=ParseMode.HTML
                )
                return
            else:
                # Игры нет, но чат уже был подключен — НЕ запускаем, только таймер
                await update.message.reply_text(
                    f"✅ Чат <b>{chat.title}</b> уже подключен!\n\n"
                    f"Сейчас игры нет, следующая {next_text} автоматически по таймеру.\n"
                    f"Бот кидает игры сам каждый час, /start больше не нужен.\n"
                    f"Топ: /top",
                    parse_mode=ParseMode.HTML
                )
                return

        # Первый раз — приветствие и сразу игра
        database.add_chat(chat.id, chat.title or "group")
        theme = get_today_theme()
        gtype = get_today_game_type()
        rules = get_game_rules_text(gtype)
        tomorrow_theme = get_tomorrow_theme()
        tomorrow_game = get_tomorrow_game_type()
        await update.message.reply_text(
            f"👋 Привет, <b>{chat.title}</b>!\n\n"
            f"Я игровой бот, буду развлекать чат каждый час с 7:00 до 23:00.\n\n"
            f"☀️ <b>Сегодня тема: {theme.upper()}</b>\n"
            f"Сейчас игра: <b>{gtype}</b>\n"
            f"{rules}\n\n"
            f"🏆 Очки: быстрее = больше, подсказки уменьшают.\n"
            f"🎯 Квест: 10 правильных за день = титул Чемпиона.\n"
            f"🌙 В 23:00 — итоги дня и анонс завтра: тема <b>{tomorrow_theme}</b> ({tomorrow_game}).\n\n"
            f"Первая игра прямо сейчас! 👇",
            parse_mode=ParseMode.HTML
        )
        try:
            await send_new_game_to_chat(context, chat.id)
        except Exception as e:
            logger.error(f"start send fail {e}")

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    theme = get_today_theme()
    gtype = get_today_game_type()
    await update.message.reply_text(
        f"🤖 <b>Как работаю:</b>\n\n"
        f"• Каждый час (7-23) сам кидаю игру, без команд\n"
        f"• Сегодня тема: <b>{theme}</b>, сейчас: <b>{gtype}</b>\n"
        f"{get_game_rules_text(gtype)}\n\n"
        f"🏆 <b>Очки:</b>\n"
        f"База зависит от игры: квиз 10, dota/кино 12-15, wordle 15, цепочка 5\n"
        f"+5 если ответил <10с, +3 если <30с, +1 если <60с\n"
        f"-2 за каждую подсказку, -1 за каждые 4 неверных попыток\n"
        f"Минимум 1 очко.\n\n"
        f"💡 <b>Подсказки:</b>\n"
        f"Для квиза — открываю буквы за неверные сообщения\n"
        f"Для эмодзи/постеров — даю жанр, год, первую букву каждые 3 попытки\n"
        f"Для цепочки — подсказываю букву\n\n"
        f"<b>Команды:</b>\n"
        f"/top - общий топ\n"
        f"/daily - топ за сегодня\n"
        f"/quest - твой квест 10/день\n"
        f"/horoscope - личный гороскоп\n"
        f"/help - это сообщение\n\n"
        f"Живу с 7:00 до 23:00, ночью сплю.",
        parse_mode=ParseMode.HTML
    )

async def top_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    board = database.get_leaderboard(update.effective_chat.id, 15)
    if not board:
        await update.message.reply_text("Пока пусто, будь первым!")
        return
    medals = ["🥇","🥈","🥉"]
    text = "🏆 <b>ТОП ЧАТА (все время)</b>\n\n"
    for i,r in enumerate(board):
        medal = medals[i] if i<3 else f"{i+1}."
        title = f" {r['title']}" if r["title"] else ""
        text+=f"{medal} {r['first_name'] or r['username']}{title} — <b>{r['score']}</b>\n"
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)

async def daily_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    top = database.get_daily_top(update.effective_chat.id)
    if not top:
        await update.message.reply_text("Сегодня пусто. Сделай 10 правильных -> Чемпион дня!")
        return
    text = "📅 <b>ТОП СЕГОДНЯ</b>\n\n"
    for i,row in enumerate(top):
        text+=f"{i+1}. {row['first_name']} — {row['correct']}/10 {'✅' if row['correct']>=10 else ''}\n"
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)

async def quest_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from datetime import date
    user = update.effective_user
    conn = database.get_conn()
    cur = conn.cursor()
    cur.execute("SELECT correct, quest_completed FROM daily_stats WHERE user_id=? AND chat_id=? AND date=?", (user.id, update.effective_chat.id, date.today().isoformat()))
    row = cur.fetchone()
    conn.close()
    correct = row["correct"] if row else 0
    comp = row["quest_completed"] if row else 0
    if comp:
        await update.message.reply_text(f"🏆 {user.first_name}, ты чемпион дня! {correct} правильных!", parse_mode=ParseMode.HTML)
    else:
        await update.message.reply_text(f"🎯 {user.first_name}: {correct}/10 до титула, осталось {10-correct}", parse_mode=ParseMode.HTML)

async def horoscope_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not config.HOROSCOPE_ENABLED:
        await update.message.reply_text("🔮 Гороскоп отключен админом.")
        return
    text = generate_funny_horoscope_for_user(update.effective_user.id, update.effective_user.first_name, config.HOROSCOPE_WITH_PROFANITY if hasattr(config, 'HOROSCOPE_WITH_PROFANITY') else False)
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)

async def mode_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Оставим для админа, но не афишируем
    chat_id = update.effective_chat.id
    if not context.args:
        chat = database.get_chat(chat_id)
        cur = chat["game_mode"] if chat else "auto"
        await update.message.reply_text(f"Текущий режим: {cur}\nТемы: {', '.join(config.DAILY_GAMES.values())}\nДля смены: /mode auto или /mode mix", parse_mode=ParseMode.HTML)
        return
    new_mode = context.args[0].lower()
    if new_mode not in config.ALL_GAME_TYPES+["auto","mix"]+list(config.GAME_POOLS.keys()):
        await update.message.reply_text("Нет такого")
        return
    database.set_chat_mode(chat_id, new_mode)
    await update.message.reply_text(f"✅ Режим {new_mode}")

# Callbacks
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    chat_id = update.effective_chat.id if update.effective_chat else query.message.chat_id
    user = query.from_user

    if data.startswith("alias_show_"):
        parts = data.split("_")
        try:
            c_id = int(parts[2]); exp_id = int(parts[3])
        except:
            await query.answer("Ошибка данных", show_alert=True)
            return
        if user.id != exp_id:
            await query.answer("Только для ведущего!", show_alert=True)
            return
        game = database.get_game(c_id)
        if not game:
            await query.answer("Игра кончилась", show_alert=True)
            return
        # Показываем слово ведущему как alert
        await query.answer(f"Слово: {game['answer'].upper()}\nОбъясняй без корня!", show_alert=True)
        return

    elif data.startswith("truth_"):
        game_row = database.get_game(chat_id)
        if not game_row or game_row["type"]!="truth":
            await query.answer("Нет игры")
            return
        extra = json.loads(game_row["extra_data"] or "{}")
        votes = extra.get("votes", {"true":[],"false":[]})
        if user.id in votes["true"] or user.id in votes["false"]:
            await query.answer("Уже голосовал!")
            return
        if data.startswith("truth_true_"):
            votes["true"].append(user.id)
            await query.answer("За Правду!")
        else:
            votes["false"].append(user.id)
            await query.answer("За Ложь!")
        extra["votes"]=votes
        database.update_game_extra(chat_id, extra)
        return

    # Для остальных callback — просто подтверждаем
    try:
        await query.answer()
    except:
        pass

# === Text Handler (основа) ===

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text: return
    chat = update.effective_chat
    if chat.type == "private": return
    chat_id = chat.id
    text = update.message.text.strip()
    if not text or text.startswith("/"): return

    user = update.effective_user
    database.ensure_user(chat_id, user.id, user.username or "", user.first_name or "Игрок")

    if not is_active_hours():
        return

    game_row = database.get_game(chat_id)
    if not game_row:
        return

    # Проверяем является ли сообщение потенциальной попыткой ответа
    # Если это просто болтовня (длинное, с эмодзи, английский и тд) — игнорим и не ставим КД
    from games.base import normalize_text, is_russian_text, is_single_word
    norm = normalize_text(text)
    if not norm:
        return

    gtype = game_row["type"]

    # Определяем потенциальная ли это попытка
    is_potential = False
    if gtype in ["quiz","dota_quiz","game_quiz","anagram","wordle","chain","alias","crocodile","dota_emoji","dota_replica","dota_image","dota_item","dota_voice"]:
        # Для этих — одно русское слово
        if is_single_word(norm) and is_russian_text(norm):
            is_potential = True
    elif gtype in ["emoji_movie","emoji_game","game_emoji_ai","movie_poster","movie_music","movie_quote"]:
        # Для эмодзи/фильмов — может быть 1-3 слова на русском
        if is_russian_text(norm.replace(' ','')):
            is_potential = True
    elif gtype in ["trivia","math","truth"]:
        # Для викторины — буква или одно слово
        if len(norm) <= 20:
            is_potential = True
    else:
        is_potential = True

    if not is_potential:
        # Обычная болтовня — не считаем игрой и не ставим КД
        return

    # Антиспам: только для потенциальных попыток
    remaining = check_cooldown(chat_id, user.id)
    if remaining > 0:
        await update.message.reply_text(f"⏳ {user.first_name}, подожди {int(remaining)+1}с — антиспам!", reply_to_message_id=update.message.message_id)
        return

    game = reconstruct_game(game_row)
    if not game_row:
        return

    game = reconstruct_game(game_row)
    if not game:
        return

    gtype = game_row["type"]
    # считаем время с начала игры
    try:
        started = datetime.fromisoformat(game_row["started_at"])
        if started.tzinfo is None:
            started = tz.localize(started)
        elapsed = (datetime.now(tz) - started).total_seconds()
    except:
        elapsed = 100

    hints_used = 0
    try:
        extra = json.loads(game_row["extra_data"] or "{}")
        hints_used = extra.get("hints_used", len(json.loads(game_row["revealed"] or "[]")))
    except:
        hints_used = 0

    # === Логика по типам ===
    if gtype in ["quiz","dota_quiz","game_quiz","hangman","anagram"]:
        is_win, msg = game.check_guess(text)
        if is_win:
            clear_cooldown(chat_id, user.id)
            points = calc_points(gtype, elapsed, hints_used, game.attempts)
            database.add_score(chat_id, user.id, user.username or "", user.first_name or "Игрок", gtype, points)
            database.delete_game(chat_id)
            board = database.get_leaderboard(chat_id,5)
            board_text="\n".join([f"{i+1}. {(r['first_name'] or r['username'])} — {r['score']}" for i,r in enumerate(board)])
            await update.message.reply_text(f"🎉 <b>{user.first_name} УГАДАЛ!</b> +{points} очков (за {int(elapsed)}с, подсказок {hints_used})\n{msg}\n\n🏆 Топ:\n{board_text}\n\nСлед игра через час.", parse_mode=ParseMode.HTML)
        else:
            set_cooldown(chat_id, user.id)
            if gtype in ["quiz","dota_quiz","game_quiz","hangman"]:
                revealed_list = json.loads(game_row["revealed"] or "[]")
                unrevealed = [i for i in range(len(game_row["answer"])) if i not in revealed_list]
                if unrevealed:
                    revealed_list.append(random.choice(unrevealed))
                    database.update_game_revealed(chat_id, revealed_list, game_row["attempts"]+1)
                    # обновляем hints_used
                    extra = json.loads(game_row["extra_data"] or "{}")
                    extra["hints_used"] = len(revealed_list)
                    database.update_game_extra(chat_id, extra)
                    if len(revealed_list) >= len(game_row["answer"]):
                        await context.bot.send_message(chat_id=chat_id, text=f"😢 Никто не угадал. Слово: <b>{game_row['answer'].upper()}</b>", parse_mode=ParseMode.HTML)
                        database.delete_game(chat_id)
                        return
                    if (game_row["attempts"]+1) % 3 == 0:
                        masked = mask_word(game_row["answer"], revealed_list)
                        await context.bot.send_message(chat_id=chat_id, text=f"🔤 Подсказка ({len(revealed_list)}/{len(game_row['answer'])}): <code>{masked}</code> 💡 -2 очка", parse_mode=ParseMode.HTML)

    elif gtype in ["wordle","trivia","emoji_movie","emoji_game","game_emoji_ai","dota_emoji","dota_replica","dota_image","dota_item","dota_voice","movie_poster","movie_music","movie_quote","crocodile","anagram","math","chain","alias","truth"]:
        # Для большинства игр одинаковая логика win -> points
        if gtype == "chain":
            is_valid, resp = game.check_guess(text)
            if is_valid:
                clear_cooldown(chat_id, user.id)
                points = calc_points(gtype, elapsed, hints_used, game.attempts)
                database.add_score(chat_id, user.id, user.username or "", user.first_name or "Игрок", gtype, points)
                extra={"last_word":game.last_word,"last_letter":game.last_letter,"used":list(game.used)}
                database.update_game_extra(chat_id, extra)
                conn=database.get_conn()
                cur=conn.cursor()
                cur.execute("UPDATE current_games SET attempts=attempts+1, answer=?, question=? WHERE chat_id=?", (game.last_word, game.last_word, chat_id))
                conn.commit(); conn.close()
                await update.message.reply_text(f"✅ {resp} +{points} очков! Буква <b>{game.last_letter.upper()}</b>", parse_mode=ParseMode.HTML)
            elif resp and len(text.split())==1:
                set_cooldown(chat_id, user.id)
                await update.message.reply_text(resp, parse_mode=ParseMode.HTML)
            else:
                set_cooldown(chat_id, user.id)
            return

        if gtype == "truth":
            vote = game.vote(text, user.id)
            if vote=="voted":
                extra=json.loads(game_row["extra_data"] or "{}")
                extra["votes"]=game.votes
                database.update_game_extra(chat_id, extra)
                await update.message.reply_text(f"✅ Голос учтен! Правда:{len(game.votes['true'])} Ложь:{len(game.votes['false'])}")
            return

        if gtype == "alias":
            extra=json.loads(game_row["extra_data"] or "{}")
            explainer_id=extra.get("explainer_id")
            if user.id==explainer_id:
                ok, err = game.check_explainer_message(text)
                if not ok:
                    database.delete_game(chat_id)
                    await update.message.reply_text(err, parse_mode=ParseMode.HTML)
                return
            is_win, msg = game.check_guess(text, user.id)
            if is_win:
                clear_cooldown(chat_id, user.id)
                points = calc_points(gtype, elapsed, hints_used, game.attempts)
                database.add_score(chat_id, user.id, user.username or "", user.first_name or "Игрок", gtype, points)
                if explainer_id:
                    database.add_score(chat_id, explainer_id,"",extra.get("explainer_name","Ведущий"),gtype,points//2)
                database.delete_game(chat_id)
                await update.message.reply_text(f"🎉 {msg} +{points} очков {user.first_name} и +{points//2} ведущему!", parse_mode=ParseMode.HTML)
            else:
                set_cooldown(chat_id, user.id)
            return

        if gtype == "wordle":
            if len((text.split()[0] if text else "")) != len(game_row["answer"]):
                return
            result = game.check_guess(text)
            is_win = result[0]
            feedback = result[1]
            extra = json.loads(game_row["extra_data"] or "{}")
            extra["history"]=getattr(game,'history',[])
            extra["hints_used"]=getattr(game,'hints_used',0)
            conn=database.get_conn()
            cur=conn.cursor()
            cur.execute("UPDATE current_games SET attempts=?, extra_data=? WHERE chat_id=?", (game.attempts, json.dumps(extra, ensure_ascii=False), chat_id))
            conn.commit(); conn.close()
            if is_win is True:
                clear_cooldown(chat_id, user.id)
                points = calc_points(gtype, elapsed, hints_used, game.attempts)
                database.add_score(chat_id, user.id, user.username or "", user.first_name or "Игрок", gtype, points)
                database.delete_game(chat_id)
                board=database.get_leaderboard(chat_id,5)
                board_text="\n".join([f"{i+1}. {(r['first_name'] or r['username'])} — {r['score']}" for i,r in enumerate(board)])
                await update.message.reply_text(f"🎉 {user.first_name} угадал WORDLE +{points}!\n{feedback}\n\n🏆 {board_text}", parse_mode=ParseMode.HTML)
            elif is_win is None:
                database.delete_game(chat_id)
                await update.message.reply_text(feedback, parse_mode=ParseMode.HTML)
            else:
                set_cooldown(chat_id, user.id)
                if feedback:
                    await update.message.reply_text(feedback, parse_mode=ParseMode.HTML)
            return

        # остальные: emoji, dota, movie, math, crocodile...
        is_win, msg = game.check_guess(text)
        if is_win:
            clear_cooldown(chat_id, user.id)
            points = calc_points(gtype, elapsed, hints_used, game.attempts)
            database.add_score(chat_id, user.id, user.username or "", user.first_name or "Игрок", gtype, points)
            database.delete_game(chat_id)
            board=database.get_leaderboard(chat_id,5)
            board_text="\n".join([f"{i+1}. {(r['first_name'] or r['username'])} — {r['score']}" for i,r in enumerate(board)])
            await update.message.reply_text(f"🎉 {user.first_name} угадал +{points} очков (за {int(elapsed)}с)!\n{msg}\n\n🏆 Топ:\n{board_text}", parse_mode=ParseMode.HTML)
        elif msg:
            set_cooldown(chat_id, user.id)
            # msg может быть подсказкой
            if "Подсказка" in msg:
                # увеличиваем hints_used
                extra=json.loads(game_row["extra_data"] or "{}")
                extra["hints_used"] = extra.get("hints_used",0)+1
                database.update_game_extra(chat_id, extra)
            await update.message.reply_text(msg, parse_mode=ParseMode.HTML)
        else:
            # просто неверный ответ без подсказки — тоже кулдаун
            set_cooldown(chat_id, user.id)

# === Отправка игр ===

def mp3_to_ogg(mp3_path: str) -> str | None:
    """Конвертит mp3 в ogg opus для voice через ffmpeg, для VPS бесплатно"""
    try:
        ogg_path = mp3_path.replace(".mp3",".ogg")
        # ffmpeg -i input.mp3 -c:a libopus -b:a 64k output.ogg -y
        subprocess.run(["ffmpeg","-y","-i",mp3_path,"-c:a","libopus","-b:a","64k",ogg_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
        if os.path.exists(ogg_path):
            return ogg_path
    except Exception as e:
        logger.error(f"ffmpeg convert fail {e}")
    return None

async def send_new_game_to_chat(context: ContextTypes.DEFAULT_TYPE, chat_id: int, forced_type: str = None):
    try:
        gtype, start_text, answer, extra = build_new_game(chat_id, forced_type)

        # Для игр с картинками
        if gtype in ["crocodile","dota_image","dota_item","movie_poster"]:
            img_url = extra.get("image_url","")
            try:
                await context.bot.send_photo(chat_id=chat_id, photo=img_url, caption=start_text, parse_mode=ParseMode.HTML)
            except Exception as e:
                logger.error(f"Photo send fail {gtype} {e}")
                sent = await context.bot.send_message(chat_id=chat_id, text=start_text+f"\n\n🖼️ {img_url}", parse_mode=ParseMode.HTML)
                conn=database.get_conn()
                cur=conn.cursor()
                cur.execute("UPDATE current_games SET message_id=? WHERE chat_id=?", (sent.message_id, chat_id))
                conn.commit(); conn.close()
            return

        # Для голосовых игр (dota_voice, movie_music, movie_quote)
        if gtype in ["dota_voice","movie_music","movie_quote"]:
            # Сначала текст
            sent = await context.bot.send_message(chat_id=chat_id, text=start_text, parse_mode=ParseMode.HTML)
            # Потом голосовое
            try:
                replica = extra.get("replica") or extra.get("movie_data",{}).get("quote","") or extra.get("movie_data",{}).get("music_desc","")
                if not replica:
                    replica = extra.get("hero_data",{}).get("replicas",["Привет"])[0] if isinstance(extra.get("hero_data"), dict) else "Угадай героя!"
                mp3_path = text_to_speech_file(replica, lang=config.TTS_LANG)
                if mp3_path:
                    ogg_path = mp3_to_ogg(mp3_path)
                    use_path = ogg_path or mp3_path
                    try:
                        # Пробуем отправить как voice
                        if ogg_path:
                            with open(ogg_path, "rb") as f:
                                await context.bot.send_voice(chat_id=chat_id, voice=f, caption=f"🔊 Слушай! +{config.BASE_POINTS.get(gtype,15)} очков")
                        else:
                            with open(mp3_path, "rb") as f:
                                await context.bot.send_audio(chat_id=chat_id, audio=f, caption=f"🔊 {replica[:50]}")
                    finally:
                        cleanup_file(mp3_path)
                        if ogg_path:
                            cleanup_file(ogg_path)
            except Exception as e:
                logger.error(f"Voice send fail {e}")
            # Сохраняем message_id
            conn=database.get_conn()
            cur=conn.cursor()
            cur.execute("UPDATE current_games SET message_id=? WHERE chat_id=?", (sent.message_id, chat_id))
            conn.commit(); conn.close()
            return

        if gtype == "truth":
            kb=InlineKeyboardMarkup([[InlineKeyboardButton("✅ Правда", callback_data=f"truth_true_{chat_id}"), InlineKeyboardButton("❌ Ложь", callback_data=f"truth_false_{chat_id}")]])
            sent=await context.bot.send_message(chat_id=chat_id, text=start_text, reply_markup=kb, parse_mode=ParseMode.HTML)
            conn=database.get_conn()
            cur=conn.cursor()
            cur.execute("UPDATE current_games SET message_id=? WHERE chat_id=?", (sent.message_id, chat_id))
            conn.commit(); conn.close()
            return

        if gtype == "alias":
            # Выбираем ведущего из активных юзеров
            users = database.get_chat_users(chat_id, 15)
            explainer = random.choice(users) if users else None
            if explainer:
                explainer_id = explainer["user_id"]
                explainer_name = explainer["first_name"]
                extra["explainer_id"]=explainer_id
                extra["explainer_name"]=explainer_name
                database.update_game_extra(chat_id, extra)
                kb=InlineKeyboardMarkup([[InlineKeyboardButton("👁️ Показать слово (только ведущему)", callback_data=f"alias_show_{chat_id}_{explainer_id}")]])
                await context.bot.send_message(chat_id=chat_id, text=f"🗣️ <b>АЛИАС</b>\nВедущий: <b>{explainer_name}</b>\nЯ шепнул слово.\n{get_game_rules_text(gtype)}", reply_markup=kb, parse_mode=ParseMode.HTML)
            else:
                await context.bot.send_message(chat_id=chat_id, text=start_text, parse_mode=ParseMode.HTML)
            return

        # Обычная игра - просто текст
        sent=await context.bot.send_message(chat_id=chat_id, text=start_text, parse_mode=ParseMode.HTML)
        conn=database.get_conn()
        cur=conn.cursor()
        cur.execute("UPDATE current_games SET message_id=? WHERE chat_id=?", (sent.message_id, chat_id))
        conn.commit(); conn.close()
        logger.info(f"Sent {gtype} to {chat_id}")

    except Exception as e:
        logger.error(f"Failed send {chat_id}: {e}", exc_info=True)

# === Jobs ===

async def hourly_job(context: ContextTypes.DEFAULT_TYPE):
    now=datetime.now(tz)
    logger.info(f"Hourly job {now} active={is_active_hours()}")
    if not is_active_hours():
        return

    for chat_row in database.get_active_chats():
        chat_id=chat_row["chat_id"]
        existing=database.get_game(chat_id)
        if existing:
            try:
                started=datetime.fromisoformat(existing["started_at"])
                if started.tzinfo is None: started=tz.localize(started)
                if (now-started).total_seconds()/3600 < 1.2:
                    continue
                await context.bot.send_message(chat_id=chat_id, text=f"⏰ Время вышло! Ответ: <b>{existing['answer'].upper()}</b>\nСкоро новая игра!", parse_mode=ParseMode.HTML)
            except Exception as e:
                logger.error(f"hourly existing check fail {e}")
            database.delete_game(chat_id)
        await send_new_game_to_chat(context, chat_id)

async def morning_job(context: ContextTypes.DEFAULT_TYPE):
    """7:00 МСК — только приветствие с правилами, без игры. Игры с 8:00"""
    now=datetime.now(tz)
    today_theme = get_today_theme()
    today_gtype = get_today_game_type()
    rules = get_game_rules_text(today_gtype)
    pool = config.GAME_POOLS.get(today_theme, [])
    pool_text = ", ".join(pool[:6])
    for chat_row in database.get_active_chats():
        chat_id=chat_row["chat_id"]
        try:
            text = (
                f"☀️ <b>Доброе утро, {chat_row['title']}!</b> ☀️\n\n"
                f"📅 <b>Сегодня тема: {today_theme.upper()}</b>\n"
                f"Игры дня: {pool_text}\n\n"
                f"🎮 <b>Сегодня будет: {today_gtype} и другие</b>\n"
                f"{rules}\n\n"
                f"🏆 Очки: база {config.BASE_POINTS.get(today_gtype,10)}, +5 за <10с, -2 за подсказку.\n"
                f"🎯 Квест: 10 правильных за день = титул Чемпиона!\n\n"
                f"Игры стартуют с {config.ACTIVE_FROM}:00 каждый час. Первая сегодня в {config.ACTIVE_FROM}:00! 👇\n"
                f"🔮 Гороскоп сегодня в {config.HOROSCOPE_TIME}."
            )
            await context.bot.send_message(chat_id=chat_id, text=text, parse_mode=ParseMode.HTML)
        except Exception as e:
            logger.error(f"Morning fail {chat_id}: {e}")

async def startup_check_job(context: ContextTypes.DEFAULT_TYPE):
    """Проверка при старте — если нет игры и сейчас день, кидаем. Утром 7:00 только приветствие."""
    now=datetime.now(tz)
    logger.info(f"Startup check {now} active={is_active_hours()}")
    today_str=date.today().isoformat()

    for chat_row in database.get_active_chats():
        chat_id=chat_row["chat_id"]
        try:
            # Если утро 7:xx и гороскоп не отправлен — отправляем утренний пост без игры
            if now.hour == 7:
                if not database.was_horoscope_sent(chat_id, today_str):
                    # проверим был ли уже morning
                    today_theme = get_today_theme()
                    today_gtype = get_today_game_type()
                    rules = get_game_rules_text(today_gtype)
                    pool = config.GAME_POOLS.get(today_theme, [])
                    pool_text = ", ".join(pool[:6])
                    await context.bot.send_message(
                        chat_id=chat_id,
                        text=(
                            f"☀️ <b>Доброе утро! Я перезапустился.</b>\n\n"
                            f"📅 Тема сегодня: <b>{today_theme.upper()}</b>\n"
                            f"Игры: {pool_text}\n"
                            f"🎮 Сегодня: <b>{today_gtype} и другие</b>\n{rules}\n\n"
                            f"Игры стартуют с {config.ACTIVE_FROM}:00."
                        ),
                        parse_mode=ParseMode.HTML
                    )
                continue  # в 7 часов игры не кидаем, только приветствие

            # Если день (8-23) и нет игры — кидаем игру
            if is_active_hours():
                existing=database.get_game(chat_id)
                if not existing:
                    logger.info(f"Startup check: no game in {chat_id}, sending")
                    await send_new_game_to_chat(context, chat_id)
                else:
                    logger.info(f"Startup check: game exists {chat_id}: {existing['type']}")
        except Exception as e:
            logger.error(f"Startup check fail {chat_id}: {e}")

async def evening_job(context: ContextTypes.DEFAULT_TYPE):
    """23:00 - итоги дня + анонс завтра"""
    now=datetime.now(tz)
    tomorrow_theme = get_tomorrow_theme()
    tomorrow_gtype = get_tomorrow_game_type()
    tomorrow_rules = get_game_rules_text(tomorrow_gtype)
    for chat_row in database.get_active_chats():
        chat_id=chat_row["chat_id"]
        try:
            # Топ за сегодня
            daily_top = database.get_daily_top(chat_id)
            daily_text = ""
            if daily_top:
                daily_text = "\n".join([f"{i+1}. {r['first_name']} — {r['correct']}/10 {'🏆' if r['correct']>=10 else ''}" for i,r in enumerate(daily_top[:10])])
            else:
                daily_text = "Сегодня никто не играл 😢"

            # Общий топ
            board = database.get_leaderboard(chat_id, 10)
            board_text = ""
            if board:
                board_text = "\n".join([f"{i+1}. {(r['first_name'] or r['username'])} — {r['score']}" for i,r in enumerate(board)])
            else:
                board_text = "Топ пуст"

            text = (
                f"🌙 <b>Итоги дня, {chat_row['title']}!</b>\n\n"
                f"📅 <b>Топ за сегодня (квест 10):</b>\n{daily_text}\n\n"
                f"🏆 <b>Общий топ чата:</b>\n{board_text}\n\n"
                f"😴 Я ухожу спать до {config.ACTIVE_FROM}:00.\n\n"
                f"📅 <b>Завтра тема: {tomorrow_theme.upper()}</b>\n"
                f"Игра: <b>{tomorrow_gtype}</b>\n"
                f"{tomorrow_rules}\n\n"
                f"Не проспи! Снова играем с {config.ACTIVE_FROM}:00. 🌟"
            )
            await context.bot.send_message(chat_id=chat_id, text=text, parse_mode=ParseMode.HTML)
            # Удаляем текущую игру на ночь
            database.delete_game(chat_id)
        except Exception as e:
            logger.error(f"Evening fail {chat_id}: {e}")

async def truth_end_job(context: ContextTypes.DEFAULT_TYPE):
    now=datetime.now(tz)
    for chat_row in database.get_active_chats():
        chat_id=chat_row["chat_id"]
        game=database.get_game(chat_id)
        if game and game["type"]=="truth":
            try:
                started=datetime.fromisoformat(game["started_at"])
                if started.tzinfo is None: started=tz.localize(started)
                if (now-started).total_seconds()/60 >= 2:
                    extra=json.loads(game["extra_data"] or "{}")
                    from games.truth_lie import TruthLieGame
                    truth_game=TruthLieGame({"statement":game["question"],"is_true":extra.get("is_true",True),"explanation":extra.get("explanation","")})
                    truth_game.votes=extra.get("votes",{"true":[],"false":[]})
                    correct_ids = truth_game.votes["true"] if extra.get("is_true") else truth_game.votes["false"]
                    for uid in correct_ids:
                        conn=database.get_conn()
                        cur=conn.cursor()
                        cur.execute("SELECT first_name, username FROM users WHERE user_id=? AND chat_id=?", (uid, chat_id))
                        r=cur.fetchone()
                        conn.close()
                        if r:
                            points = calc_points("truth", 30, 0, 0)
                            database.add_score(chat_id, uid, r["username"] or "", r["first_name"] or "Игрок","truth",points)
                    await context.bot.send_message(chat_id=chat_id, text=truth_game.result_text(), parse_mode=ParseMode.HTML)
                    database.delete_game(chat_id)
            except Exception as e:
                logger.error(f"Truth end fail {e}")

async def chain_timeout_job(context: ContextTypes.DEFAULT_TYPE):
    """Цепочка слов — таймер 15 минут. Если молчат 15 мин — закрываем и кидаем новую."""
    now=datetime.now(tz)
    timeout_min = 15
    for chat_row in database.get_active_chats():
        chat_id=chat_row["chat_id"]
        game=database.get_game(chat_id)
        if not game or game["type"]!="chain":
            continue
        try:
            started=datetime.fromisoformat(game["started_at"])
            if started.tzinfo is None:
                started=tz.localize(started)
            elapsed_min = (now - started).total_seconds() / 60
            if elapsed_min >= timeout_min:
                # Таймаут цепочки
                extra=json.loads(game["extra_data"] or "{}")
                last_word = extra.get("last_word","?")
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=f"⏰ Цепочка слов зависла на 15 мин! Последнее слово было <b>{last_word.upper()}</b>.\nЗапускаю новую игру!",
                    parse_mode=ParseMode.HTML
                )
                database.delete_game(chat_id)
                await send_new_game_to_chat(context, chat_id)
        except Exception as e:
            logger.error(f"Chain timeout fail {chat_id}: {e}")

async def horoscope_job(context: ContextTypes.DEFAULT_TYPE):
    if not config.HOROSCOPE_ENABLED:
        return
    now=datetime.now(tz)
    today_str=date.today().isoformat()
    try:
        h,m=map(int, config.HOROSCOPE_TIME.split(":"))
        target=dtime(h,m)
    except:
        target=dtime(8,0)
    for chat_row in database.get_active_chats():
        chat_id=chat_row["chat_id"]
        if database.was_horoscope_sent(chat_id, today_str): continue
        if now.hour!=target.hour: continue
        users=database.get_chat_users(chat_id,20)
        if not users: continue
        try:
            text=build_morning_horoscope_message(users)
            await context.bot.send_message(chat_id=chat_id, text=text, parse_mode=ParseMode.HTML)
            database.mark_horoscope_sent(chat_id, today_str)
        except Exception as e:
            logger.error(f"Horoscope fail {chat_id}: {e}")

async def handle_new_members(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Приветствие когда бота добавили в группу - сразу правила"""
    chat = update.effective_chat
    if not update.message or not update.message.new_chat_members:
        return
    me = await context.bot.get_me()
    bot_added = any(m.id == me.id for m in update.message.new_chat_members)
    if not bot_added:
        return
    database.add_chat(chat.id, chat.title or "group")
    theme = get_today_theme()
    gtype = get_today_game_type()
    rules = get_game_rules_text(gtype)
    tomorrow_theme = get_tomorrow_theme()
    tomorrow_game = get_tomorrow_game_type()
    await update.message.reply_text(
        f"👋 Всем привет! Спасибо что добавили меня в <b>{chat.title}</b>!\n\n"
        f"Я — игровой бот, кидаю игры каждый час 7:00-23:00.\n\n"
        f"📅 <b>Сегодня тема: {theme.upper()}</b>\n"
        f"Игры: {', '.join(config.GAME_POOLS.get(theme, [])[:6])}\n\n"
        f"🎮 <b>Сейчас будет: {gtype}</b>\n"
        f"{rules}\n\n"
        f"🏆 Очки: быстрее = больше, подсказки -2\n"
        f"🎯 10 правильных за день = титул Чемпиона!\n"
        f"🌙 В 23:00 — итоги дня и анонс завтра ({tomorrow_theme} → {tomorrow_game}).\n\n"
        f"Сделайте меня админом и напишите /start — сразу запущу игру!",
        parse_mode=ParseMode.HTML
    )
    try:
        await send_new_game_to_chat(context, chat.id)
    except Exception as e:
        logger.error(f"new member send fail {e}")

def start_web_admin_in_thread():
    if not config.WEB_ADMIN_ENABLED: return
    def run():
        try:
            import uvicorn
            from web_admin import app
            uvicorn.run(app, host="0.0.0.0", port=config.WEB_ADMIN_PORT, log_level="warning")
        except Exception as e:
            logger.error(f"Web admin fail {e}")
    t=threading.Thread(target=run, daemon=True)
    t.start()

def main():
    database.init_db()
    start_web_admin_in_thread()
    app = Application.builder().token(config.BOT_TOKEN).build()

    # Только инфо-команды, без запуска игр
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("top", top_cmd))
    app.add_handler(CommandHandler("daily", daily_cmd))
    app.add_handler(CommandHandler("quest", quest_cmd))
    app.add_handler(CommandHandler("horoscope", horoscope_cmd))
    app.add_handler(CommandHandler("mode", mode_cmd))  # для админа, скрытый

    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, handle_new_members))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    jq=app.job_queue
    jq.run_repeating(hourly_job, interval=config.QUESTION_INTERVAL_MINUTES*60, first=15)
    jq.run_repeating(truth_end_job, interval=60, first=30)
    jq.run_repeating(horoscope_job, interval=60, first=20)
    jq.run_repeating(chain_timeout_job, interval=60, first=60)
    jq.run_once(startup_check_job, when=20, name="startup_check")
    try:
        # Утреннее приветствие в 7:00 МСК (MORNING_TIME), гороскоп в HOROSCOPE_TIME (может быть 9:00)
        morning_h = int(config.MORNING_TIME.split(":")[0])
        morning_m = int(config.MORNING_TIME.split(":")[1])
        jq.run_daily(morning_job, time=dtime(hour=morning_h, minute=morning_m, tzinfo=tz), name="morning")
        # Вечерний в 23:00
        jq.run_daily(evening_job, time=dtime(hour=config.ACTIVE_TO, minute=0, tzinfo=tz), name="evening")
    except Exception as e:
        logger.error(f"run_daily fail {e}")

    print(f"Bot v4.2 started. Theme today {get_today_theme()}, game {get_today_game_type()}, interval {config.QUESTION_INTERVAL_MINUTES}m, AI {config.AI_PROVIDER}, TTS {config.TTS_ENABLED}")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__=="__main__":
    main()
