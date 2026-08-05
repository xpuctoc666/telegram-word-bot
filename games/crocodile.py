import random
import requests
from ai_generator import generate_alias_word

class CrocodileGame:
    """
    Крокодил: бот генерирует картинку по слову, чат угадывает.
    Использует бесплатный image API Pollinations.
    """
    def __init__(self, word=None):
        self.word = (word or generate_alias_word()).lower()
        self.attempts = 0
        self.image_url = f"https://image.pollinations.ai/prompt/{self.word} cartoon style simple?width=512&height=512&nologo=true"

    def start_text(self):
        return (
            f"🐊 <b>КРОКОДИЛ</b>\n\n"
            f"Я загадал слово и сгенерировал картинку!\n"
            f"Угадайте слово по картинке.\n"
            f"Картинка ниже 👇\n"
            f"Слово из {len(self.word)} букв, начинается на <b>{self.word[0].upper()}</b>"
        )

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts += 1
        if self.word in t or t == self.word:
            return True, f"🎉 Это было <b>{self.word.upper()}</b>! Угадали за {self.attempts} попыток."
        # подсказки каждые 5 попыток
        if self.attempts % 5 == 0:
            return False, f"Пока никто не угадал 🐊 Подсказка: {len(self.word)} букв, первая {self.word[0].upper()}"
        return False, None
