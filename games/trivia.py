import json
import random
from .base import normalize_text, is_russian_text, is_single_word

QUESTIONS = []
try:
    with open("questions.json", "r", encoding="utf-8") as f:
        base = json.load(f)
        QUESTIONS = base
except:
    QUESTIONS = [{"question": "Столица Франции?", "answer": "париж", "category": "география"}]

class TriviaGame:
    def __init__(self, question_obj=None):
        if not question_obj:
            question_obj = random.choice(QUESTIONS)
        self.question = question_obj["question"]
        self.answer = normalize_text(question_obj["answer"])
        self.category = question_obj.get("category", "общее")
        pool = [q["answer"] for q in QUESTIONS if normalize_text(q["answer"]) != self.answer]
        fakes = random.sample(pool, min(3, len(pool)))
        self.options = fakes + [self.answer]
        random.shuffle(self.options)
        self.correct_index = self.options.index(self.answer)
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        opts_text = "\n".join([f"{chr(65+i)}. {opt.upper()}" for i, opt in enumerate(self.options)])
        return (
            f"🎯 ВИКТОРИНА [{self.category.upper()}]\n\n"
            f"<b>{self.question}</b>\n\n"
            f"{opts_text}\n\n"
            f"Отвечайте буквой (А, Б, В, Г) или словом на русском, без точки!"
        )

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t:
            return False, None
        self.attempts += 1

        letters = ["а","б","в","г","a","b","c","d"]
        mapping = {"а":0,"б":1,"в":2,"г":3,"a":0,"b":1,"c":2,"d":3}
        first = t[0] if t else ""
        if first in mapping:
            idx = mapping[first]
            if idx < len(self.options):
                if idx == self.correct_index:
                    return True, f"Верно! {chr(65+idx)}. {self.answer.upper()}"
                else:
                    return False, f"❌ {t.upper()} - неверно!"

        # Проверка по слову — строго одно слово, русское, длина как ответ
        if not is_single_word(t) or not is_russian_text(t):
            return False, None
        if len(t) != len(self.answer):
            return False, None
        if t == self.answer:
            return True, f"Правильно! Ответ: <b>{self.answer.upper()}</b>"

        return False, None
