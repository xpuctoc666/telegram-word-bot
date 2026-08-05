import random
import json
from ai_generator import generate_emoji_puzzle
import config

class EmojiGame:
    def __init__(self, puzzle=None):
        if puzzle is None:
            try:
                puzzle = generate_emoji_puzzle()
            except:
                with open(config.EMOJI_PATH, "r", encoding="utf-8") as f:
                    puzzles = json.load(f)
                puzzle = random.choice(puzzles)
        self.emojis = puzzle["emojis"]
        self.answer = puzzle["answer"].lower()
        self.hint = puzzle.get("hint","")
        self.attempts = 0

    def start_text(self):
        return (
            f"🎬 <b>УГАДАЙ ПО ЭМОДЗИ</b> 🍿\n\n"
            f"{self.emojis}\n\n"
            f"Что это? Фильм / мультфильм / сериал\n"
            f"Подсказка: {self.hint}\n"
            f"Пишите ответы в чат!"
        )

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts += 1
        # нечеткое сравнение - если ответ содержится
        if self.answer in t or t in self.answer or any(word in t for word in self.answer.split() if len(word)>3):
            return True, f"🎉 Правильно! {self.emojis} = <b>{self.answer.upper()}</b>"
        # точное вхождение каждого слова?
        answer_words = self.answer.split()
        if len(answer_words)>1:
            # если 2 из 3 слов угаданы
            matched = sum(1 for w in answer_words if w in t)
            if matched >= len(answer_words)*0.6 and len(t)>=3:
                return True, f"🎉 Почти! Засчитаю: {self.emojis} = <b>{self.answer.upper()}</b>"
        if self.attempts % 4 == 0:
            revealed = self.answer[:self.attempts//2] + "▢"*(len(self.answer)-self.attempts//2)
            return False, f"Подсказка: {revealed} ({len(self.answer)} букв)"
        return False, None
