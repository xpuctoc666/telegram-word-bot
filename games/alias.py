import random
from .base import normalize_text, is_russian_text, is_single_word
from ai_generator import generate_alias_word

class AliasGame:
    def __init__(self, word=None, explainer_id=None, explainer_name=None):
        self.word = normalize_text(word or generate_alias_word())
        self.explainer_id = explainer_id
        self.explainer_name = explainer_name
        self.guessed = False
        self.attempts = 0
        self.forbidden = [self.word[:3], self.word[:4]] if len(self.word)>4 else [self.word]

    def start_text(self):
        return (
            f"🗣️ <b>АЛИАС</b>\n\n"
            f"Ведущий: <b>{self.explainer_name}</b>\n"
            f"Я шепнул слово кнопкой.\n"
            f"Ведущий объясняет без корня: {', '.join(self.forbidden)}\n"
            f"Остальные угадывают одним словом на русском, без точки!"
        )

    def check_explainer_message(self, text: str):
        t = normalize_text(text)
        for f in self.forbidden:
            if f in t and len(f)>=3:
                return False, f"🚫 Запрещенный корень <b>{f}</b>! Слово было <b>{self.word.upper()}</b>, раунд сгорел!"
        return True, None

    def check_guess(self, text: str, user_id: int):
        if user_id == self.explainer_id:
            return False, None
        t = normalize_text(text)
        if not t or not is_single_word(t) or not is_russian_text(t):
            return False, None
        if len(t) != len(self.word):
            return False, None
        self.attempts += 1
        if t == self.word:
            self.guessed = True
            return True, f"🎉 Слово <b>{self.word.upper()}</b> угадано!"
        return False, None
