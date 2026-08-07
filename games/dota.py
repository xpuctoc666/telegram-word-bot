import random
import json
import os
import config
from .base import normalize_text, is_russian_text

HEROES = []
try:
    with open("dota_heroes.json", "r", encoding="utf-8") as f:
        HEROES = json.load(f)
except:
    try:
        with open("/home/user/telegram-word-bot/dota_heroes.json", "r", encoding="utf-8") as f:
            HEROES = json.load(f)
    except:
        HEROES = [
            {"name":"pudge","localized":"Пудж","emoji_puzzle":"🥩🪝","replicas":["Свежее мясо!"],"image_prompt":"pudge dota 2 hero"}
        ]

def pick_hero():
    return random.choice(HEROES)

class DotaEmojiGame:
    def __init__(self, hero=None):
        self.hero = hero or pick_hero()
        self.answer = normalize_text(self.hero["localized"])
        self.emojis = self.hero.get("emoji_puzzle","🤷")
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return f"🎮 <b>ГЕРОЙ ДОТЫ ПО ЭМОДЗИ</b>\n\n{self.emojis}\n\nУгадай героя на русском, без точки!"

    def get_hint(self):
        self.hints_used+=1
        if self.hints_used==1:
            return f"💡 Роль: {self.hero.get('role','')}"
        return f"💡 Первая буква {self.hero['localized'][0].upper()}, {len(self.answer)} букв"

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t or not is_russian_text(t):
            return False, None
        self.attempts += 1
        if t == self.answer or self.hero["name"].lower() in t:
            return True, f"🎉 Это <b>{self.hero['localized']} ({self.hero['name']})</b>! {self.emojis}"
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class DotaReplicaGame:
    def __init__(self, hero=None):
        self.hero = hero or pick_hero()
        self.answer = normalize_text(self.hero["localized"])
        import random
        replicas = self.hero.get("replicas", ["Свежее мясо!"])
        self.replica = random.choice(replicas)
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return f"🔊 <b>ГЕРОЙ ПО ФРАЗЕ</b>\n\n💬 \"<i>{self.replica}</i>\"\n\nКакой герой? Пиши на русском!"

    def get_hint(self):
        self.hints_used+=1
        return f"💡 Роль: {self.hero.get('role','')}, на {self.answer[0].upper()}..."

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t or not is_russian_text(t):
            return False, None
        self.attempts += 1
        if t == self.answer or self.hero["name"].lower() in t:
            return True, f"🎉 Правильно! Это <b>{self.hero['localized']}</b>: \"{self.replica}\""
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class DotaImageGame:
    def __init__(self, hero=None):
        self.hero = hero or pick_hero()
        self.answer = normalize_text(self.hero["localized"])
        self.attempts = 0
        self.hints_used = 0
        base = self.hero.get('image_prompt','dota 2 hero')
        detailed = f"{base}, dota 2 hero portrait, no item, no icon, no text, dark background, cinematic"
        self.image_url = f"https://image.pollinations.ai/prompt/{detailed}?width=512&height=768&nologo=true&enhance=true&seed={random.randint(1,999999)}"

    def start_text(self):
        return f"🖼️ <b>ГЕРОЙ ПО АРТУ</b>\n\nНейросеть нарисовала героя. Кто это? Пиши на русском!"

    def get_hint(self):
        self.hints_used+=1
        return f"💡 Роль: {self.hero.get('role','')}, на {self.answer[0].upper()}..."

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t or not is_russian_text(t):
            return False, None
        self.attempts += 1
        if t == self.answer or self.hero["name"].lower() in t:
            return True, f"🎉 Это <b>{self.hero['localized']}</b>!"
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class DotaVoiceGame:
    def __init__(self, hero=None):
        self.hero = hero or pick_hero()
        self.answer = normalize_text(self.hero["localized"])
        replicas = self.hero.get("replicas", ["Свежее мясо!"])
        self.replica = random.choice(replicas)
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return f"🎙️ <b>ГЕРОЙ ПО ГОЛОСУ</b>\n\nСейчас голосовое с репликой! Слушай и угадывай на русском."

    def get_hint(self):
        self.hints_used+=1
        return f"💡 Роль: {self.hero.get('role','')}"

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t or not is_russian_text(t):
            return False, None
        self.attempts += 1
        if t == self.answer or self.hero["name"].lower() in t:
            return True, f"🎉 Да! Это <b>{self.hero['localized']}</b>: \"{self.replica}\""
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class DotaItemGame:
    def __init__(self, hero=None):
        from .item import DotaItemGame as ItemGame
        self._inner = ItemGame()
        self.hero = {"localized": self._inner.answer, "name": self._inner.answer_en}
        self.answer = normalize_text(self._inner.answer)
        self.image_url = self._inner.image_url
        self.data = self._inner.data
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return self._inner.start_text()

    def get_hint(self):
        return self._inner.get_hint()

    def check_guess(self, text: str):
        t = normalize_text(text)
        if not t or not is_russian_text(t):
            return False, None
        return self._inner.check_guess(text)
