import random
import config
from ai_generator import generate_movie_poster_data, generate_movie_music_data

class MoviePosterGame:
    def __init__(self, data=None):
        self.data = data or generate_movie_poster_data()
        self.answer = self.data["answer"].lower()
        self.hint = self.data.get("hint","")
        self.genre = self.data.get("genre","")
        self.year = self.data.get("year","")
        self.poster_prompt = self.data.get("poster_prompt", f"movie poster {self.answer}")
        self.image_url = f"https://image.pollinations.ai/prompt/{self.poster_prompt} movie poster style?width=512&height=768&nologo=true&seed={random.randint(1,99999)}"
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return (
            f"🖼️ <b>УГАДАЙ ФИЛЬМ ПО AI-ПОСТЕРУ</b>\n\n"
            f"Я сгенерировал постер через нейронку (Pollinations, бесплатно)!\n"
            f"Угадайте что за фильм.\n"
            f"Картинка ниже 👇\n"
            f"Подсказка: жанр {self.genre}, год ~{self.year}\n"
            f"Очки: база 15, -2 за подсказку, +5 за скорость <10с"
        )

    def get_hint(self):
        self.hints_used += 1
        hints = [
            f"Подсказка 1: жанр — {self.genre}",
            f"Подсказка 2: {self.hint}",
            f"Подсказка 3: начинается на {self.answer[0].upper()}, букв {len(self.answer)}",
            f"Подсказка 4: год {self.year}",
        ]
        idx = min(self.hints_used-1, len(hints)-1)
        return hints[idx]

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts += 1
        # нечеткое совпадение
        ans_words = self.answer.split()
        if self.answer in t or t in self.answer:
            return True, f"🎉 Это <b>{self.data['answer']}</b>! ({self.year})"
        # если хотя бы 2 слова из названия угаданы
        matched = sum(1 for w in ans_words if len(w)>2 and w.lower() in t)
        if matched >= max(1, len(ans_words)//2) and len(t)>=3:
            return True, f"🎉 Почти! Засчитано: <b>{self.data['answer']}</b>"
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class MovieMusicGame:
    def __init__(self, data=None):
        self.data = data or generate_movie_music_data()
        self.answer = self.data["answer"].lower()
        self.music_desc = self.data.get("music_desc","известный саундтрек")
        self.quote = self.data.get("quote","")
        self.hint = self.data.get("hint","")
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return (
            f"🎵 <b>УГАДАЙ ФИЛЬМ ПО МУЗЫКЕ И ЦИТАТЕ</b>\n\n"
            f"🎧 Описание саундтрека: <i>{self.music_desc}</i>\n"
            f"💬 Цитата: \"<i>{self.quote}</i>\"\n\n"
            f"Что за фильм?\n"
            f"Подсказка: {self.hint}\n"
            f"Через 30 сек пришлю голосовую подсказку с цитатой!"
        )

    def get_hint(self):
        self.hints_used+=1
        return f"Подсказка: {self.hint}, первая буква {self.answer[0].upper()}, букв {len(self.answer)}"

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts+=1
        if self.answer in t or t in self.answer:
            return True, f"🎉 Да! Это <b>{self.data['answer']}</b>!"
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class MovieQuoteGame:
    def __init__(self, data=None):
        self.data = data or generate_movie_music_data()
        self.answer = self.data["answer"].lower()
        self.quote = self.data.get("quote", self.data.get("music_desc",""))
        self.hint = self.data.get("hint","")
        self.attempts=0
        self.hints_used=0

    def start_text(self):
        return (
            f"💬 <b>УГАДАЙ ФИЛЬМ ПО ЦИТАТЕ</b>\n\n"
            f"\"<i>{self.quote}</i>\"\n\n"
            f"Из какого фильма?\n"
            f"Подсказка: {self.hint}"
        )

    def get_hint(self):
        self.hints_used+=1
        return f"Подсказка: {self.hint}, начинается на {self.answer[0].upper()}"

    def check_guess(self, text: str):
        t=text.lower().strip()
        self.attempts+=1
        if self.answer in t or t in self.answer:
            return True, f"🎉 Верно! <b>{self.data['answer']}</b> - \"{self.quote}\""
        if self.attempts%3==0:
            return False, self.get_hint()
        return False, None
