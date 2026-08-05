"""
Простая веб-админка для бота на FastAPI
Запуск: python web_admin.py
Откроется на http://localhost:8000 - пароль из config WEB_ADMIN_TOKEN
Показывает топы, чаты, активные игры
"""
import json
import os
from datetime import date
from fastapi import FastAPI, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import sqlite3
from typing import List

import config
import database

app = FastAPI(title="Word Bot Admin", docs_url="/docs")

security = HTTPBasic()

def check_auth(credentials: HTTPBasicCredentials = Depends(security)):
    if not config.WEB_ADMIN_ENABLED:
        raise HTTPException(status_code=404)
    # Логин любой, пароль = токен
    if credentials.password != config.WEB_ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized", headers={"WWW-Authenticate": "Basic"})
    return True

def get_db():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/health")
def health():
    # без авторизации, для проверки что админка жива
    return {"status": "ok", "port": config.WEB_ADMIN_PORT, "time": str(__import__('datetime').datetime.now())}

# HTML шаблон
DASHBOARD_HTML = """
<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Word Bot Admin</title>
<style>
body{font-family: sans-serif;background:#0f0f0f;color:#eee;margin:0;padding:20px;}
h1{color:#ffcc00}
.card{background:#1e1e1e;border-radius:12px;padding:16px;margin:12px 0;box-shadow:0 4px 12px rgba(0,0,0,.5)}
table{width:100%;border-collapse:collapse}
th,td{padding:8px 10px;border-bottom:1px solid #333;text-align:left}
th{color:#ffcc00}
a{color:#4da6ff}
.badge{display:inline-block;background:#333;padding:2px 8px;border-radius:8px;font-size:12px}
</style></head><body>
<h1>🤖 Word Bot Admin</h1>
<div class="card">
<strong>Бот активен:</strong> {active_from}:00 - {active_to}:00 {tz}<br>
<strong>Интервал:</strong> каждые {interval} мин<br>
<strong>AI провайдер:</strong> {ai_provider}<br>
<strong>Вопросов в базе:</strong> {q_count}<br>
<strong>Чатов:</strong> {chat_count}
</div>

<div class="card"><h2>💬 Чаты</h2>
<table><tr><th>ID</th><th>Название</th><th>Режим</th><th>Игра</th></tr>
{chat_rows}
</table></div>

<div class="card"><h2>🏆 Глобальный топ (сумма по всем чатам)</h2>
<table><tr><th>#</th><th>Имя</th><th>Скор</th><th>Quiz</th><th>Wordle</th><th>Дуэли</th></tr>
{global_top}
</table></div>

<div class="card"><h2>🎯 Сегодняшний топ (daily quest)</h2>
<table><tr><th>Чат</th><th>Игрок</th><th>Правильных сегодня</th></tr>
{daily_rows}
</table></div>

<div class="card"><h2>🎮 Активные игры</h2>
<table><tr><th>Чат</th><th>Тип</th><th>Ответ</th><th>Попыток</th><th>Когда</th></tr>
{game_rows}
</table></div>

<div class="card"><h2>🔧 API</h2>
<ul>
<li><a href="/api/chats">/api/chats</a> - список чатов JSON</li>
<li><a href="/api/leaderboard">/api/leaderboard?chat_id=...</a> - топ чата</li>
<li><a href="/api/questions">/api/questions?limit=10</a> - случайные вопросы</li>
<li><a href="/api/stats">/api/stats</a> - статистика</li>
</ul>
</div>

<div class="card"><small>Bot disk usage: ~50MB | DB: {db_size}</small></div>
</body></html>
"""

@app.get("/", response_class=HTMLResponse)
def dashboard(auth: bool = Depends(check_auth)):
    conn = get_db()
    cur = conn.cursor()
    
    # counts
    try:
        with open(config.QUESTIONS_PATH, "r", encoding="utf-8") as f:
            q_data = json.load(f)
            q_count = len(q_data)
    except:
        q_count = 0

    cur.execute("SELECT * FROM chats")
    chats = cur.fetchall()
    chat_count = len(chats)

    # chat rows
    chat_rows_html = ""
    cur.execute("SELECT * FROM current_games")
    games = {g["chat_id"]: g for g in cur.fetchall()}
    for c in chats:
        game = games.get(c["chat_id"])
        game_type = game["type"] if game else "—"
        chat_rows_html += f"<tr><td>{c['chat_id']}</td><td>{c['title']}</td><td>{c['game_mode']}</td><td><span class='badge'>{game_type}</span></td></tr>"

    # global top
    cur.execute("SELECT user_id, first_name, username, SUM(score) as total, SUM(quiz_wins) as q, SUM(wordle_wins) as w, SUM(duel_wins) as d FROM users GROUP BY user_id ORDER BY total DESC LIMIT 15")
    global_top = cur.fetchall()
    global_html = ""
    for i,g in enumerate(global_top):
        name = g["first_name"] or g["username"] or str(g["user_id"])
        global_html += f"<tr><td>{i+1}</td><td>{name}</td><td>{g['total']}</td><td>{g['q']}</td><td>{g['w']}</td><td>{g['d']}</td></tr>"

    # daily
    today = date.today().isoformat()
    cur.execute("SELECT ds.chat_id, u.first_name, ds.correct FROM daily_stats ds JOIN users u ON ds.user_id=u.user_id AND ds.chat_id=u.chat_id WHERE ds.date=? ORDER BY ds.correct DESC LIMIT 20", (today,))
    daily = cur.fetchall()
    daily_html = ""
    for d in daily:
        daily_html += f"<tr><td>{d['chat_id']}</td><td>{d['first_name']}</td><td>{d['correct']}</td></tr>"

    # games
    cur.execute("SELECT * FROM current_games ORDER BY started_at DESC LIMIT 20")
    active_games = cur.fetchall()
    game_html = ""
    for g in active_games:
        game_html += f"<tr><td>{g['chat_id']}</td><td>{g['type']}</td><td>{g['answer'][:20]}</td><td>{g['attempts']}</td><td>{g['started_at'][:16]}</td></tr>"

    conn.close()

    db_size = "—"
    try:
        size = os.path.getsize(config.DB_PATH)
        db_size = f"{size/1024/1024:.2f} MB"
    except:
        pass

    html = DASHBOARD_HTML.format(
        active_from=config.ACTIVE_FROM,
        active_to=config.ACTIVE_TO,
        tz=config.TIMEZONE,
        interval=config.QUESTION_INTERVAL_MINUTES,
        ai_provider=config.AI_PROVIDER,
        q_count=q_count,
        chat_count=chat_count,
        chat_rows=chat_rows_html or "<tr><td colspan=4>Нет чатов</td></tr>",
        global_top=global_html or "<tr><td colspan=6>Нет игроков</td></tr>",
        daily_rows=daily_html or "<tr><td colspan=3>Сегодня еще никто не играл</td></tr>",
        game_rows=game_html or "<tr><td colspan=5>Нет активных игр</td></tr>",
        db_size=db_size
    )
    return HTMLResponse(content=html)

@app.get("/api/chats")
def api_chats(auth: bool = Depends(check_auth)):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM chats")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return JSONResponse(content=rows)

@app.get("/api/leaderboard")
def api_leaderboard(chat_id: int = None, auth: bool = Depends(check_auth)):
    conn = get_db()
    cur = conn.cursor()
    if chat_id:
        cur.execute("SELECT * FROM users WHERE chat_id=? ORDER BY score DESC LIMIT 50", (chat_id,))
    else:
        cur.execute("SELECT chat_id, user_id, first_name, score FROM users ORDER BY score DESC LIMIT 100")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return JSONResponse(content=rows)

@app.get("/api/questions")
def api_questions(limit: int = 5, category: str = None):
    try:
        with open(config.QUESTIONS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        import random
        if category:
            data = [q for q in data if q.get("category")==category]
        sample = random.sample(data, min(limit, len(data)))
        return JSONResponse(content=sample)
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)

@app.get("/api/stats")
def api_stats(auth: bool = Depends(check_auth)):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) as cnt FROM chats")
    chats = cur.fetchone()["cnt"]
    cur.execute("SELECT COUNT(*) as cnt FROM users")
    users = cur.fetchone()["cnt"]
    cur.execute("SELECT COUNT(*) as cnt FROM current_games")
    games = cur.fetchone()["cnt"]
    cur.execute("SELECT COUNT(*) as cnt FROM duels")
    duels = cur.fetchone()["cnt"]
    conn.close()
    return {"chats": chats, "users": users, "active_games": games, "duels": duels, "questions": "see /api/questions"}

if __name__ == "__main__":
    import uvicorn
    database.init_db()
    print(f"Starting admin on http://0.0.0.0:{config.WEB_ADMIN_PORT} - login any, password={config.WEB_ADMIN_TOKEN}")
    uvicorn.run(app, host="0.0.0.0", port=config.WEB_ADMIN_PORT)
