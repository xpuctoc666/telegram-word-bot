import random
from .base import normalize_text, is_russian_text
from ai_generator import generate_movie_poster_data, generate_movie_music_data

class MoviePosterGame:
    def __init__(self, data=None):
        self.data = data or generate_movie_poster_data()
        self.answer = normalize_text(self.data["answer"])
        self.hint = self.data.get("hint","")
        self.genre = self.data.get("genre","")
        self.year = self.data.get("year","")
        raw_prompt = self.data.get("poster_prompt", f"movie poster {self.answer}")
        detailed = f"{raw_prompt}, cinematic movie poster, no text, no title, no letters, no watermark, dramatic lighting, 4k"
        self.poster_prompt = detailed
        self.image_url = f"https://image.pollinations.ai/prompt/{detailed}?width=512&height=768&nologo=true&enhance=true&seed={random.randint(1,999999)}"
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return f"🖼️ <b>ФИЛЬМ ПО ПОСТЕРУ</b>\n\nНейросеть нарисовала постер без названия. Угадай фильм на русском!"

    def get_hint(self):
        self.hints_used += 1
        if self.hints_used == 1:
            return f"💡 Жанр: {self.genre}, год ~{self.year}"
        elif self.hints_used == 2:
            return f"💡 {self.hint}"
        else:
            return f"💡 Начинается на {self.answer[0].upper()}, {len(self.answer)} букв"

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t or not is_russian_text(t.replace(' ','')):
            return False, None
        self.attempts += 1
        if t == self.answer or self.answer in t:
            return True, f"🎉 Это <b>{self.data['answer']}</b>! ({self.year})"
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class MovieMusicGame:
    def __init__(self, data=None):
        self.data = data or generate_movie_music_data()
        self.answer = normalize_text(self.data["answer"])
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
            f"Что за фильм? Пиши на русском, без точки!"
        )

    def get_hint(self):
        self.hints_used+=1
        return f"💡 {self.hint}, на {self.answer[0].upper()}..."

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t or not is_russian_text(t.replace(' ','')):
            return False, None
        self.attempts+=1
        if t == self.answer or self.answer in t:
            return True, f"🎉 Да! Это <b>{self.data['answer']}</b>!"
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class MovieQuoteGame:
    def __init__(self, data=None):
        self.data = data or generate_movie_music_data()
        self.answer = normalize_text(self.data["answer"])
        self.quote = self.data.get("quote", self.data.get("music_desc",""))
        self.hint = self.data.get("hint","")
        self.attempts=0
        self.hints_used=0

    def start_text(self):
        return f"💬 <b>ФИЛЬМ ПО ЦИТАТЕ</b>\n\n\"<i>{self.quote}</i>\"\n\nИз какого фильма? На русском!"

    def get_hint(self):
        self.hints_used+=1
        return f"💡 {self.hint}, на {self.answer[0].upper()}"

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t or not is_russian_text(t.replace(' ','')):
            return False, None
        self.attempts+=1
        if t == self.answer or self.answer in t:
            return True, f"🎉 Верно! <b>{self.data['answer']}</b> - \"{self.quote}\""
        if self.attempts%3==0:
            return False, self.get_hint()
        return False, None
