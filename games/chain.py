import random
import json
from .base import mask_word

class ChainGame:
    """
    Цепочка слов: бот пишет арбуз, следующий на З, и т.д.
    """
    def __init__(self, start_word=None, used=None, last_letter=None):
        if start_word is None:
            try:
                with open("words_ru.txt", "r", encoding="utf-8") as f:
                    words = [w.strip().lower() for w in f if w.strip()]
                start_word = random.choice(words)
            except:
                start_word = "арбуз"
        self.last_word = start_word.lower()
        self.last_letter = self._get_last_valid_letter(self.last_word)
        self.used = set(used or [self.last_word])
        self.score = 0

    def _get_last_valid_letter(self, word: str) -> str:
        # В русском для игры города не используют ь,ъ,ы - берем предпоследнюю
        for c in reversed(word):
            if c not in ['ь','ъ','ы','й']:
                return c
        return word[-1]

    def start_text(self):
        return (
            f"🔗 <b>ЦЕПОЧКА СЛОВ</b> 🔗\n\n"
            f"Я начинаю: <b>{self.last_word.upper()}</b>\n"
            f"Вам на букву: <b>{self.last_letter.upper()}</b>\n\n"
            f"Правила: пишите слово на последнюю букву предыдущего. Нельзя повторяться. Кто не может - проигрывает.\n"
            f"Пишите в чат!"
        )

    def check_guess(self, text: str):
        t = text.lower().strip().split()[0]
        if len(t) < 2:
            return False, None
        if t in self.used:
            return False, f"❌ Слово <b>{t.upper()}</b> уже было! Попробуйте другое на <b>{self.last_letter.upper()}</b>"
        if t[0] != self.last_letter:
            return False, f"❌ Нужно на букву <b>{self.last_letter.upper()}</b>, а не {t[0].upper()}"
        # валидно
        self.used.add(t)
        self.last_word = t
        self.last_letter = self._get_last_valid_letter(t)
        self.score += 1
        return True, f"✅ <b>{t.upper()}</b> принято! Следующая буква: <b>{self.last_letter.upper()}</b>"
