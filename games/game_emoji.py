import random
from ai_generator import generate_emoji_game_puzzle, generate_emoji_puzzle

class GameEmojiGame:
    """Угадай ИГРУ по эмодзи"""
    def __init__(self, data=None):
        self.data = data or generate_emoji_game_puzzle()
        # data format {"emojis": "🧱⛏️", "answer": "майнкрафт", "hint": "..."}
        if isinstance(self.data, dict) and "emoji_puzzle" in self.data:
            # from dota
            self.emojis = self.data.get("emoji_puzzle","🎮")
            self.answer = self.data.get("localized","игра").lower()
            self.hint = self.data.get("emoji_hint","игра")
        else:
            self.emojis = self.data.get("emojis","🎮")
            self.answer = self.data.get("answer","игра").lower()
            self.hint = self.data.get("hint","игра")
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return (
            f"🎮 <b>УГАДАЙ ИГРУ ПО ЭМОДЗИ</b>\n\n"
            f"{self.emojis}\n\n"
            f"Подсказка: {self.hint}\n"
            f"Что за игра?\n\n"
            f"Очки: 12 база, +5 за скорость, -2 за подсказку"
        )

    def get_hint(self):
        self.hints_used+=1
        hints = [
            f"Подсказка: жанр/категория — {self.hint}",
            f"Подсказка: начинается на {self.answer[0].upper()}, букв {len(self.answer)}",
            f"Подсказка: {self.emojis} — подумай еще!",
        ]
        return hints[min(self.hints_used-1, len(hints)-1)]

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts+=1
        if self.answer in t or t in self.answer:
            return True, f"🎉 Это <b>{self.data.get('answer', self.answer).upper() if 'answer' in self.data else self.answer.upper()}</b>! {self.emojis}"
        # частичное совпадение
        if len(t)>=3 and (t[:4] in self.answer or self.answer[:4] in t):
            return True, f"🎉 Засчитано! Это <b>{self.answer.upper()}</b> {self.emojis}"
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

# Для совместимости с ранее
class GameEmojiAIGame(GameEmojiGame):
    pass
