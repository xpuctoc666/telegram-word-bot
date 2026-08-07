import random
import json
from .base import normalize_text
from ai_generator import generate_true_false

class TruthLieGame:
    def __init__(self, statement_obj=None):
        if statement_obj is None:
            statement_obj = generate_true_false()
        self.statement = statement_obj["statement"]
        self.is_true = statement_obj["is_true"]
        self.explanation = statement_obj.get("explanation","")
        self.votes = {"true": [], "false": []}
        self.attempts = 0

    def start_text(self):
        return (
            f"🤔 <b>ПРАВДА ИЛИ ЛОЖЬ?</b> 🤥\n\n"
            f"<b>{self.statement}</b>\n\n"
            f"Голосуйте:\n"
            f"✅ Правда — пишите <code>правда</code>\n"
            f"❌ Ложь — пишите <code>ложь</code>\n\n"
            f"Через 2 минуты итоги! Пиши на русском, без точки."
        )

    def vote(self, text: str, user_id: int):
        t = normalize_text(text)
        true_words = ["правда","истина","да"]
        false_words = ["ложь","неправда","нет","брехня"]
        if any(w == t or w in t for w in true_words):
            if user_id not in self.votes["true"] and user_id not in self.votes["false"]:
                self.votes["true"].append(user_id)
            return "voted"
        if any(w == t or w in t for w in false_words):
            if user_id not in self.votes["true"] and user_id not in self.votes["false"]:
                self.votes["false"].append(user_id)
            return "voted"
        return None

    def check_guess(self, text: str):
        return False, None

    def result_text(self):
        total_true = len(self.votes["true"])
        total_false = len(self.votes["false"])
        win_side = "правда" if self.is_true else "ложь"
        return (
            f"📊 <b>Результат: {win_side.upper()}</b>!\n\n"
            f"{self.statement}\n"
            f"Объяснение: {self.explanation}\n\n"
            f"За правду: {total_true}\n"
            f"За ложь: {total_false}\n\n"
            f"Победили: {win_side}!"
        )
