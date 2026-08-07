import random
from .base import normalize_text, is_russian_text

class EmojiGame:
    def __init__(self, puzzle=None):
        if puzzle is None:
            puzzle = {"emojis":"🦁👑","answer":"король лев","hint":"мульт"}
        self.emojis = puzzle.get("emojis","🎬")
        self.answer = normalize_text(puzzle.get("answer","фильм"))
        self.hint = puzzle.get("hint","")
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return (
            f"🎬 <b>УГАДАЙ ПО ЭМОДЗИ</b> 🍿\n\n"
            f"{self.emojis}\n\n"
            f"Подсказка: {self.hint}\n"
            f"Пиши ответ на русском, без точки!"
        )

    def get_hint(self):
        self.hints_used+=1
        if self.hints_used==1:
            return f"💡 Подсказка: {self.hint}"
        return f"💡 Начинается на {self.answer[0].upper()}, букв {len(self.answer)}"

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t:
            return False, None
        # Для эмодзи-игр разрешаем несколько слов, но только русские
        if not is_russian_text(t.replace(' ','')):
            # если не русский — игнор (было английское раньше, теперь все русское)
            # но проверим хотя бы без пробела
            if not t.replace(' ','').isalpha():
                pass
        self.attempts+=1
        # Точное совпадение или почти
        if t == self.answer:
            return True, f"🎉 Правильно! {self.emojis} = <b>{self.answer.upper()}</b>"
        # Если ответ из 2 слов, достаточно 80% совпадения
        if len(self.answer.split())>1:
            # считаем сколько слов из ответа есть в guess
            ans_words = self.answer.split()
            matched = sum(1 for w in ans_words if w in t)
            if matched >= len(ans_words)*0.6 and len(t)>=3:
                return True, f"🎉 Засчитано: {self.emojis} = <b>{self.answer.upper()}</b>"
        else:
            if t == self.answer:
                return True, f"🎉 Правильно! {self.emojis} = <b>{self.answer.upper()}</b>"
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None
