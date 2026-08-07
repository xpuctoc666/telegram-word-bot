import random
from .base import normalize_text, is_russian_text, is_single_word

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

WORDS_5 = [w for w in WORDS if len(w) == 5]
if not WORDS_5:
    WORDS_5 = WORDS

def wordle_feedback(secret: str, guess: str) -> str:
    secret = secret.lower()
    guess = guess.lower()
    result = ["⬜"] * len(secret)
    secret_chars = list(secret)
    guess_chars = list(guess)
    for i in range(min(len(secret), len(guess))):
        if guess_chars[i] == secret_chars[i]:
            result[i] = "🟩"
            secret_chars[i] = None
            guess_chars[i] = None
    for i in range(len(guess_chars)):
        if guess_chars[i] is None:
            continue
        if guess_chars[i] in secret_chars:
            result[i] = "🟨"
            secret_chars[secret_chars.index(guess_chars[i])] = None
    return "".join(result)

class WordleGame:
    def __init__(self, answer=None):
        self.answer = (answer or random.choice(WORDS_5)).lower()
        self.attempts = 0
        self.history = []
        self.max_attempts = 6
        self.hints_used = 0

    def start_text(self):
        return (
            f"🟩 WORDLE ДНЯ 🟨\n\n"
            f"Я загадал слово из {len(self.answer)} букв.\n"
            f"У вас {self.max_attempts} попыток на весь чат!\n"
            f"Пишите ОДНО слово из {len(self.answer)} букв на русском, без точки, без двух слов!\n\n"
            f"🟩 - на месте\n🟨 - есть но не там\n⬜ - нет"
        )

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t:
            return False, None
        # Только одно слово
        if not is_single_word(t):
            return False, None
        # Только русский
        if not is_russian_text(t):
            return False, None
        # Строго длина
        if len(t) != len(self.answer):
            return False, None

        self.attempts += 1
        feedback = wordle_feedback(self.answer, t)
        self.history.append((t, feedback))
        history_text = "\n".join([f"{f} {g.upper()}" for g,f in self.history[-5:]])

        if t == self.answer:
            return True, f"{feedback} {t.upper()}\n\n🎉 Слово угадано!"

        if self.attempts >= self.max_attempts:
            return None, f"{history_text}\n\n😢 Попытки кончились! Слово было: <b>{self.answer.upper()}</b>"

        return False, f"{history_text}\n\nПопытка {self.attempts}/{self.max_attempts}"
