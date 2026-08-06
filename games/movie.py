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
        raw_prompt = self.data.get("poster_prompt", f"movie poster {self.answer}")
        # Глубокий промпт без текста
        detailed = (
            f"{raw_prompt}, "
            f"cinematic movie poster, no text, no title, no letters, no watermark, "
            f"dramatic lighting, highly detailed, 4k, movie poster style, "
            f"no people names, no credits"
        )
        self.poster_prompt = detailed
        self.image_url = f"https://image.pollinations.ai/prompt/{detailed}?width=512&height=768&nologo=true&enhance=true&seed={random.randint(1,999999)}"
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return (
            f"🖼️ <b>ФИЛЬМ ПО ПОСТЕРУ</b>\n\n"
            f"Нейросеть нарисовала постер без названия. Угадай фильм!\n"
            f"Картинка ниже 👇"
        )

    def get_hint(self):
        self.hints_used += 1
        if self.hints_used == 1:
            return f"💡 Жанр: {self.genre}, год ~{self.year}"
        elif self.hints_used == 2:
            return f"💡 Подсказка: {self.hint}"
        else:
            return f"💡 Начинается на {self.answer[0].upper()}, {len(self.answer)} букв"

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts += 1
        if self.answer in t or t in self.answer:
            return True, f"🎉 Это <b>{self.data['answer']}</b>! ({self.year})"
        matched = sum(1 for w in self.answer.split() if len(w)>2 and w in t)
        if matched >= max(1, len(self.answer.split())//2) and len(t)>=3:
            return True, f"🎉 Засчитано: <b>{self.data['answer']}</b>"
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
            f"🎵 <b>ФИЛЬМ ПО МУЗЫКЕ</b>\n\n"
            f"🎧 Саундтрек: <i>{self.music_desc}</i>\n"
            f"💬 Цитата: \"<i>{self.quote}</i>\"\n\n"
            f"Что за фильм?\n"
            f"Через 30 сек — голосовая подсказка!"
        )

    def get_hint(self):
        self.hints_used+=1
        if self.hints_used==1:
            return f"💡 Подсказка: {self.hint}"
        return f"💡 Первая буква {self.answer[0].upper()}, {len(self.answer)} букв"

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
            f"💬 <b>ФИЛЬМ ПО ЦИТАТЕ</b>\n\n"
            f"\"<i>{self.quote}</i>\"\n\n"
            f"Из какого фильма?"
        )

    def get_hint(self):
        self.hints_used+=1
        if self.hints_used==1:
            return f"💡 {self.hint}"
        return f"💡 Начинается на {self.answer[0].upper()}"

    def check_guess(self, text: str):
        t=text.lower().strip()
        self.attempts+=1
        if self.answer in t or t in self.answer:
            return True, f"🎉 Верно! <b>{self.data['answer']}</b> - \"{self.quote}\""
        if self.attempts%3==0:
            return False, self.get_hint()
        return False, None
