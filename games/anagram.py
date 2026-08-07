import random
from .base import scramble_word, normalize_text, is_russian_text, is_single_word

WORDS = []
try:
    with open("words_ru.txt", "r", encoding="utf-8") as f:
        WORDS = [w.strip().lower() for w in f if len(w.strip()) >= 4]
except:
    try:
        with open("/home/user/telegram-word-bot/words_ru.txt", "r", encoding="utf-8") as f:
            WORDS = [w.strip().lower() for w in f if len(w.strip()) >= 4]
    except:
        WORDS = ["пицца","кошка","море","огонь","земля"]

class AnagramGame:
    def __init__(self, answer=None):
        self.answer = (answer or random.choice(WORDS)).lower()
        self.scrambled = scramble_word(self.answer)
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return (
            f"🔀 АНАГРАММА ДНЯ 🔀\n\n"
            f"Расшифруйте слово:\n"
            f"<b><code>{self.scrambled.upper()}</code></b>\n\n"
            f"Подсказка: {len(self.answer)} букв, первая '{self.answer[0].upper()}'\n"
            f"Пишите ОДНО слово на русском!"
        )

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t or not is_single_word(t) or not is_russian_text(t):
            return False, None
        if len(t) != len(self.answer):
            return False, None
        self.attempts += 1
        if t == self.answer:
            return True, f"Верно! {self.scrambled.upper()} -> {self.answer.upper()}"
        if self.attempts % 5 == 0:
            self.hints_used+=1
            return False, f"Напоминаю: <code>{self.scrambled.upper()}</code> ({len(self.answer)} букв)"
        return False, None
