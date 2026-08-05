import random
from ai_generator import generate_alias_word

class AliasGame:
    """
    Алиас: бот шепчет слово одному, он объясняет, другие угадывают.
    """
    def __init__(self, word=None, explainer_id=None, explainer_name=None):
        self.word = (word or generate_alias_word()).lower()
        self.explainer_id = explainer_id
        self.explainer_name = explainer_name
        self.guessed = False
        self.attempts = 0
        # Запрещенные корни - первые 3 буквы
        self.forbidden = [self.word[:3], self.word[:4]] if len(self.word)>4 else [self.word]

    def start_text(self):
        return (
            f"🗣️ <b>АЛИАС</b>\n\n"
            f"Ведущий: <b>{self.explainer_name}</b>\n"
            f"Я шепнул ему слово в личку (кнопкой ниже).\n"
            f"Ведущий должен объяснить слово в чате, НЕ используя однокоренные слова: {', '.join(self.forbidden)}\n"
            f"Остальные угадывают!\n\n"
            f"Ведущий, нажми кнопку чтобы увидеть слово 👇"
        )

    def check_explainer_message(self, text: str):
        """Проверяем, не спалил ли ведущий слово корнем"""
        t = text.lower()
        for f in self.forbidden:
            if f in t and len(f)>=3:
                return False, f"🚫 Ведущий использовал запрещенный корень <b>{f}</b>! Слово было <b>{self.word.upper()}</b>, раунд сгорел!"
        return True, None

    def check_guess(self, text: str, user_id: int):
        if user_id == self.explainer_id:
            return None # ведущий не угадывает
        t = text.lower().strip()
        self.attempts += 1
        if self.word in t or t == self.word:
            self.guessed = True
            return True, f"🎉 Слово <b>{self.word.upper()}</b> угадано!"
        return False, None
