import random
from .base import normalize_text, is_russian_text
from ai_generator import generate_emoji_game_puzzle, generate_emoji_puzzle

class GameEmojiGame:
    def __init__(self, data=None):
        self.data = data or generate_emoji_game_puzzle()
        if isinstance(self.data, dict) and "emoji_puzzle" in self.data:
            self.emojis = self.data.get("emoji_puzzle","🎮")
            self.answer = normalize_text(self.data.get("localized","игра"))
            self.hint = self.data.get("emoji_hint","игра")
        else:
            self.emojis = self.data.get("emojis","🎮")
            self.answer = normalize_text(self.data.get("answer","игра"))
            self.hint = self.data.get("hint","игра")
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return (
            f"🎮 <b>УГАДАЙ ИГРУ ПО ЭМОДЗИ</b>\n\n"
            f"{self.emojis}\n\n"
            f"Подсказка: {self.hint}\n"
            f"Пиши на русском, без точки!"
        )

    def get_hint(self):
        self.hints_used+=1
        if self.hints_used==1:
            return f"💡 Жанр: {self.hint}"
        return f"💡 Начинается на {self.answer[0].upper()}, букв {len(self.answer)}"

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t:
            return False, None
        if not is_russian_text(t.replace(' ','')):
            return False, None
        self.attempts+=1
        if t == self.answer:
            return True, f"🎉 Это <b>{self.answer.upper()}</b>! {self.emojis}"
        # для двухсловных ответов — частичное совпадение 60%
        ans_words = self.answer.split()
        if len(ans_words)>1:
            matched = sum(1 for w in ans_words if w in t)
            if matched >= len(ans_words)*0.6:
                return True, f"🎉 Засчитано! Это <b>{self.answer.upper()}</b> {self.emojis}"
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class GameEmojiAIGame(GameEmojiGame):
    pass
