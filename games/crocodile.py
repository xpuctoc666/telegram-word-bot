import random
from .base import normalize_text, is_russian_text, is_single_word
from ai_generator import generate_alias_word

class CrocodileGame:
    def __init__(self, word=None):
        self.word = normalize_text(word or generate_alias_word())
        self.attempts = 0
        self.hints_used = 0
        prompt = (
            f"simple cute cartoon illustration of {self.word}, "
            f"for guessing game, white background, "
            f"centered object, no person, no character, no text, no watermark, "
            f"flat vector style, high detail, game asset icon"
        )
        self.image_url = f"https://image.pollinations.ai/prompt/{prompt}?width=512&height=512&nologo=true&enhance=true&seed={random.randint(1,999999)}"

    def start_text(self):
        return (
            f"🐊 <b>КРОКОДИЛ</b>\n\n"
            f"Нейросеть нарисовала слово. Что это?\n"
            f"Картинка ниже 👇\n"
            f"Слово из {len(self.word)} букв, на русском, без точки!"
        )

    def get_hint(self):
        self.hints_used+=1
        if self.hints_used==1:
            return f"💡 Первая буква {self.word[0].upper()}, букв {len(self.word)}"
        return f"💡 {self.word[0].upper()}...{self.word[-1]} ({len(self.word)} букв)"

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t or not is_single_word(t) or not is_russian_text(t):
            return False, None
        if len(t) != len(self.word):
            return False, None
        self.attempts += 1
        if t == self.word:
            return True, f"🎉 Это было <b>{self.word.upper()}</b>!"
        if self.attempts % 4 == 0:
            return False, self.get_hint()
        return False, None
