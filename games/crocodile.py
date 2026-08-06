import random
from ai_generator import generate_alias_word

class CrocodileGame:
    """
    Крокодил: бот генерирует картинку по слову через нейронку.
    Глубокий промпт чтобы не было лишних людей/текста
    """
    def __init__(self, word=None):
        self.word = (word or generate_alias_word()).lower()
        self.attempts = 0
        self.hints_used = 0
        # Глубокий промпт — только предмет/слово, без палева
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
            f"Нейросеть нарисовала загаданное слово. Что это?\n"
            f"Картинка ниже 👇\n"
            f"Слово из {len(self.word)} букв"
        )

    def get_hint(self):
        self.hints_used+=1
        if self.hints_used==1:
            return f"💡 Подсказка: первая буква {self.word[0].upper()}, букв {len(self.word)}"
        return f"💡 Подсказка: {self.word[0].upper()}...{self.word[-1]} ({len(self.word)} букв)"

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts += 1
        if self.word in t or t == self.word:
            return True, f"🎉 Это было <b>{self.word.upper()}</b>!"
        if self.attempts % 4 == 0:
            return False, self.get_hint()
        return False, None
