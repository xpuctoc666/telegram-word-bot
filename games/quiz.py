import json
import random
import os
from .base import mask_word, reveal_random_letter

QUESTIONS = []
def load_questions():
    global QUESTIONS
    paths = [
        "questions.json",
        "questions_full.json",
        "dota_questions.json",
        "game_questions.json",
        "/home/user/telegram-word-bot/questions.json",
        "/home/user/telegram-word-bot/questions_full.json",
        "/home/user/telegram-word-bot/dota_questions.json",
        "/home/user/telegram-word-bot/game_questions.json",
    ]
    all_q = []
    for p in paths:
        try:
            if os.path.exists(p):
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        all_q.extend(data)
        except:
            pass
    # дедуп
    seen=set()
    uniq=[]
    for q in all_q:
        key = (q.get("question","")[:100].lower(), q.get("answer","").lower())
        if key in seen:
            continue
        seen.add(key)
        uniq.append(q)
    QUESTIONS = uniq if uniq else [{"question": "Столица Франции?", "answer": "париж", "category": "география"}]
    return QUESTIONS

load_questions()

class QuizGame:
    def __init__(self, question_obj, revealed=None):
        self.question = question_obj["question"]
        self.answer = question_obj["answer"].lower().strip()
        self.category = question_obj.get("category", "общее")
        self.hint = question_obj.get("hint", "")
        self.revealed = revealed if revealed is not None else []
        self.attempts = 0

    def get_masked(self):
        return mask_word(self.answer, self.revealed)

    def start_text(self):
        cat = f"[{self.category.upper()}]"
        masked = self.get_masked()
        text = f"{cat} ❓ <b>{self.question}</b>\n\n"
        text += f"Слово: <code>{masked}</code> ({len(self.answer)} букв)\n"
        if self.hint:
            text += f"💡 Подсказка: {self.hint}\n"
        text += "\nПишите ответ в чат! За каждое сообщение без правильного ответа откроется буква."
        return text

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts += 1
        # поддержка алиасов
        aliases = [self.answer]
        # если в вопросе есть aliases поле? пока нет, но для dota
        if self.answer in t or t == self.answer:
            return True, f"Правильно! Ответ: <b>{self.answer.upper()}</b>"
        # проверка алиасов через вхождение
        for alias in aliases:
            if alias in t:
                return True, f"Правильно! Ответ: <b>{self.answer.upper()}</b>"
        return False, None

    def on_wrong(self, reveal_count=1):
        self.revealed = reveal_random_letter(self.answer, self.revealed, reveal_count)
        masked = self.get_masked()
        if len(self.revealed) >= len(self.answer):
            return f"Слово было: <b>{self.answer.upper()}</b>\nНикто не угадал 😢\nНовая игра через час!", True
        return f"Буквы открываются: <code>{masked}</code>  ({len(self.revealed)}/{len(self.answer)})", False

    @staticmethod
    def pick_random(category=None):
        pool = QUESTIONS
        if category and category != "all":
            pool = [q for q in QUESTIONS if q.get("category") == category or category in q.get("category","")]
            if not pool:
                pool = QUESTIONS
        return random.choice(pool)

def get_categories():
    return sorted(list(set(q.get("category","общее") for q in QUESTIONS)))
