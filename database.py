import sqlite3
import json
import os
from datetime import datetime, date
from typing import Optional, List

DB_PATH = "data/bot.db"

def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS chats (
        chat_id INTEGER PRIMARY KEY,
        title TEXT,
        is_active INTEGER DEFAULT 1,
        game_mode TEXT DEFAULT 'auto',
        last_game_type TEXT,
        created_at TEXT,
        settings TEXT
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER,
        chat_id INTEGER,
        username TEXT,
        first_name TEXT,
        score INTEGER DEFAULT 0,
        quiz_wins INTEGER DEFAULT 0,
        wordle_wins INTEGER DEFAULT 0,
        duel_wins INTEGER DEFAULT 0,
        chain_wins INTEGER DEFAULT 0,
        math_wins INTEGER DEFAULT 0,
        emoji_wins INTEGER DEFAULT 0,
        alias_wins INTEGER DEFAULT 0,
        total_messages INTEGER DEFAULT 0,
        zodiac TEXT,
        title TEXT,
        PRIMARY KEY (user_id, chat_id)
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS current_games (
        chat_id INTEGER PRIMARY KEY,
        type TEXT,
        question TEXT,
        answer TEXT,
        category TEXT,
        revealed TEXT,
        attempts INTEGER DEFAULT 0,
        message_id INTEGER,
        started_at TEXT,
        extra_data TEXT
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS duels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER,
        player1_id INTEGER,
        player1_name TEXT,
        player2_id INTEGER,
        player2_name TEXT,
        words TEXT,
        current_index INTEGER DEFAULT 0,
        scores TEXT,
        status TEXT DEFAULT 'pending',
        message_id INTEGER,
        created_at TEXT
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS daily_stats (
        user_id INTEGER,
        chat_id INTEGER,
        date TEXT,
        correct INTEGER DEFAULT 0,
        quest_completed INTEGER DEFAULT 0,
        PRIMARY KEY (user_id, chat_id, date)
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS horoscope_log (
        chat_id INTEGER,
        date TEXT,
        sent INTEGER DEFAULT 0,
        PRIMARY KEY (chat_id, date)
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS question_ratings (
        question TEXT PRIMARY KEY,
        likes INTEGER DEFAULT 0,
        dislikes INTEGER DEFAULT 0
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS recent_questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER,
        question TEXT,
        answer TEXT,
        game_type TEXT,
        used_at TEXT
    )""")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_recent_chat ON recent_questions(chat_id, used_at)")
    conn.commit()
    conn.close()

def add_chat(chat_id: int, title: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT OR IGNORE INTO chats (chat_id, title, created_at, settings) VALUES (?, ?, ?, ?)
    """, (chat_id, title, datetime.now().isoformat(), json.dumps({})))
    cur.execute("UPDATE chats SET is_active=1, title=? WHERE chat_id=?", (title, chat_id))
    conn.commit()
    conn.close()

def get_active_chats() -> List[sqlite3.Row]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM chats WHERE is_active=1")
    rows = cur.fetchall()
    conn.close()
    return rows

def set_chat_mode(chat_id: int, mode: str):
    conn = get_conn()
    conn.cursor().execute("UPDATE chats SET game_mode=? WHERE chat_id=?", (mode, chat_id))
    conn.commit()
    conn.close()

def save_game(chat_id: int, gtype: str, question: str, answer: str, category: str, message_id: int = None, extra_data: dict = None):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT OR REPLACE INTO current_games 
        (chat_id, type, question, answer, category, revealed, attempts, message_id, started_at, extra_data)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        chat_id, gtype, question, answer.lower(), category,
        json.dumps([]), 0, message_id,
        datetime.now().isoformat(),
        json.dumps(extra_data or {}, ensure_ascii=False)
    ))
    conn.commit()
    conn.close()

def get_game(chat_id: int) -> Optional[sqlite3.Row]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM current_games WHERE chat_id=?", (chat_id,))
    row = cur.fetchone()
    conn.close()
    return row

def update_game_revealed(chat_id: int, revealed: List[int], attempts: int, message_id: int = None):
    conn = get_conn()
    cur = conn.cursor()
    if message_id:
        cur.execute("UPDATE current_games SET revealed=?, attempts=?, message_id=? WHERE chat_id=?",
                    (json.dumps(revealed), attempts, message_id, chat_id))
    else:
        cur.execute("UPDATE current_games SET revealed=?, attempts=? WHERE chat_id=?",
                    (json.dumps(revealed), attempts, chat_id))
    conn.commit()
    conn.close()

def update_game_extra(chat_id: int, extra: dict):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE current_games SET extra_data=? WHERE chat_id=?", (json.dumps(extra, ensure_ascii=False), chat_id))
    conn.commit()
    conn.close()

def delete_game(chat_id: int):
    conn = get_conn()
    conn.cursor().execute("DELETE FROM current_games WHERE chat_id=?", (chat_id,))
    conn.commit()
    conn.close()

def add_score(chat_id: int, user_id: int, username: str, first_name: str, game_type: str, points: int = 1):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO users (user_id, chat_id, username, first_name, score)
        VALUES (?, ?, ?, ?, 0)
        ON CONFLICT(user_id, chat_id) DO NOTHING
    """, (user_id, chat_id, username, first_name))
    cur.execute("UPDATE users SET username=?, first_name=?, total_messages=total_messages+1 WHERE user_id=? AND chat_id=?",
                (username, first_name, user_id, chat_id))
    
    field_map = {
        "quiz": "quiz_wins",
        "wordle": "wordle_wins",
        "duel": "duel_wins",
        "chain": "chain_wins",
        "math": "math_wins",
        "emoji": "emoji_wins",
        "alias": "alias_wins",
        "crocodile": "alias_wins",
        "trivia": "quiz_wins",
        "anagram": "quiz_wins",
        "truth": "quiz_wins"
    }
    win_field = field_map.get(game_type, "quiz_wins")
    cur.execute(f"UPDATE users SET score=score+?, {win_field}={win_field}+1 WHERE user_id=? AND chat_id=?",
                (points, user_id, chat_id))
    conn.commit()
    conn.close()
    # daily stats
    add_daily_correct(user_id, chat_id)

def add_daily_correct(user_id: int, chat_id: int):
    today = date.today().isoformat()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO daily_stats (user_id, chat_id, date, correct)
        VALUES (?, ?, ?, 1)
        ON CONFLICT(user_id, chat_id, date) DO UPDATE SET correct=correct+1
    """, (user_id, chat_id, today))
    conn.commit()
    # check quest
    cur.execute("SELECT correct FROM daily_stats WHERE user_id=? AND chat_id=? AND date=?", (user_id, chat_id, today))
    row = cur.fetchone()
    if row and row["correct"] >= 10:
        cur.execute("SELECT quest_completed FROM daily_stats WHERE user_id=? AND chat_id=? AND date=?", (user_id, chat_id, today))
        r = cur.fetchone()
        if r and r["quest_completed"]==0:
            cur.execute("UPDATE daily_stats SET quest_completed=1 WHERE user_id=? AND chat_id=? AND date=?", (user_id, chat_id, today))
            cur.execute("UPDATE users SET title='🏆 Чемпион дня' WHERE user_id=? AND chat_id=?", (user_id, chat_id))
            conn.commit()
            conn.close()
            return True
    conn.close()
    return False

def get_daily_top(chat_id: int, today: str = None):
    if not today:
        today = date.today().isoformat()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT ds.user_id, u.first_name, u.username, ds.correct 
        FROM daily_stats ds JOIN users u ON ds.user_id=u.user_id AND ds.chat_id=u.chat_id
        WHERE ds.chat_id=? AND ds.date=? ORDER BY ds.correct DESC LIMIT 10
    """, (chat_id, today))
    rows = cur.fetchall()
    conn.close()
    return rows

def get_leaderboard(chat_id: int, limit: int = 10) -> List[sqlite3.Row]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT user_id, username, first_name, score, quiz_wins, wordle_wins, duel_wins, title
        FROM users WHERE chat_id=? ORDER BY score DESC LIMIT ?
    """, (chat_id, limit))
    rows = cur.fetchall()
    conn.close()
    return rows

def get_chat(chat_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM chats WHERE chat_id=?", (chat_id,))
    row = cur.fetchone()
    conn.close()
    return row

# Duels
def create_duel(chat_id: int, p1_id: int, p1_name: str, p2_id: int, p2_name: str, words: List[str]):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO duels (chat_id, player1_id, player1_name, player2_id, player2_name, words, current_index, scores, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 0, ?, 'active', ?)
    """, (chat_id, p1_id, p1_name, p2_id, p2_name, json.dumps(words, ensure_ascii=False), json.dumps({str(p1_id):0, str(p2_id):0}), datetime.now().isoformat()))
    duel_id = cur.lastrowid
    conn.commit()
    conn.close()
    return duel_id

def get_active_duel(chat_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM duels WHERE chat_id=? AND status='active' ORDER BY id DESC LIMIT 1", (chat_id,))
    row = cur.fetchone()
    conn.close()
    return row

def update_duel_score(duel_id: int, scores: dict, current_index: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE duels SET scores=?, current_index=? WHERE id=?", (json.dumps(scores), current_index, duel_id))
    conn.commit()
    conn.close()

def finish_duel(duel_id: int):
    conn = get_conn()
    conn.cursor().execute("UPDATE duels SET status='finished' WHERE id=?", (duel_id,))
    conn.commit()
    conn.close()

def ensure_user(chat_id: int, user_id: int, username: str, first_name: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO users (user_id, chat_id, username, first_name)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id, chat_id) DO NOTHING
    """, (user_id, chat_id, username, first_name))
    conn.commit()
    conn.close()

def get_chat_users(chat_id: int, limit=20):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE chat_id=? ORDER BY total_messages DESC LIMIT ?", (chat_id, limit))
    rows = cur.fetchall()
    conn.close()
    return rows

def was_horoscope_sent(chat_id: int, date_str: str) -> bool:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT sent FROM horoscope_log WHERE chat_id=? AND date=?", (chat_id, date_str))
    row = cur.fetchone()
    conn.close()
    return row is not None and row["sent"]==1

def mark_horoscope_sent(chat_id: int, date_str: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT OR REPLACE INTO horoscope_log (chat_id, date, sent) VALUES (?, ?, 1)", (chat_id, date_str))
    conn.commit()
    conn.close()

# === Анти-повтор вопросов ===
def add_recent_question(chat_id: int, question: str, answer: str, game_type: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO recent_questions (chat_id, question, answer, game_type, used_at) VALUES (?, ?, ?, ?, ?)",
                (chat_id, question[:500], answer.lower()[:200], game_type, datetime.now().isoformat()))
    # Чистим старые — оставляем последние 100 на чат
    cur.execute("""
        DELETE FROM recent_questions WHERE id NOT IN (
            SELECT id FROM recent_questions WHERE chat_id=? ORDER BY used_at DESC LIMIT 100
        ) AND chat_id=?
    """, (chat_id, chat_id))
    conn.commit()
    conn.close()

def get_recent_answers(chat_id: int, limit: int = 50) -> set:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT answer FROM recent_questions WHERE chat_id=? ORDER BY used_at DESC LIMIT ?", (chat_id, limit))
    rows = cur.fetchall()
    conn.close()
    return set(r["answer"].lower() for r in rows)

def get_recent_questions(chat_id: int, limit: int = 50) -> set:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT question FROM recent_questions WHERE chat_id=? ORDER BY used_at DESC LIMIT ?", (chat_id, limit))
    rows = cur.fetchall()
    conn.close()
    return set(r["question"][:200].lower() for r in rows)

def is_recent_duplicate(chat_id: int, question: str, answer: str, check_answer_only: bool = True) -> bool:
    recent_answers = get_recent_answers(chat_id, 80)
    recent_q = get_recent_questions(chat_id, 80)
    ans_lower = answer.lower().strip()
    q_lower = question[:200].lower().strip()
    if ans_lower in recent_answers:
        return True
    if not check_answer_only and q_lower in recent_q:
        return True
    # Проверка по эмодзи — если такой же набор эмодзи уже был
    # question для emoji — это сами эмодзи, их тоже проверяем
    if q_lower and q_lower in recent_q:
        return True
    return False
