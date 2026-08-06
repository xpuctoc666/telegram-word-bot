import random
import json
import os
import config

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
        self.answer = self.hero["localized"].lower()
        self.aliases = [self.hero["name"].lower(), self.hero["localized"].lower()]
        self.emojis = self.hero.get("emoji_puzzle","🤷")
        self.hint = self.hero.get("emoji_hint","Герой Доты")
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return (
            f"🎮 <b>ГЕРОЙ ДОТЫ ПО ЭМОДЗИ</b>\n\n"
            f"{self.emojis}\n\n"
            f"Угадай героя! Эмодзи намекают на способности."
        )

    def get_hint(self):
        self.hints_used+=1
        if self.hints_used==1:
            return f"💡 Роль: {self.hero.get('role','')}"
        return f"💡 Первая буква {self.hero['localized'][0].upper()}, {len(self.hero['localized'])} букв"

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts += 1
        possible = [self.hero["name"].lower(), self.hero["localized"].lower()]
        for p in possible:
            if len(p)>=3 and (p in t or t in p):
                return True, f"🎉 Это <b>{self.hero['localized']} ({self.hero['name']})</b>! {self.emojis}"
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class DotaReplicaGame:
    def __init__(self, hero=None):
        self.hero = hero or pick_hero()
        self.answer = self.hero["localized"].lower()
        replicas = self.hero.get("replicas", ["Свежее мясо!"])
        self.replica = random.choice(replicas)
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return (
            f"🔊 <b>ГЕРОЙ ПО ФРАЗЕ</b>\n\n"
            f"💬 \"<i>{self.replica}</i>\"\n\n"
            f"Какой герой это говорит?"
        )

    def get_hint(self):
        self.hints_used+=1
        return f"💡 Роль: {self.hero.get('role','')}, на {self.answer[0].upper()}..."

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts += 1
        if self.hero["name"].lower() in t or self.hero["localized"].lower() in t:
            return True, f"🎉 Правильно! Это <b>{self.hero['localized']}</b>: \"{self.replica}\""
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class DotaImageGame:
    def __init__(self, hero=None):
        self.hero = hero or pick_hero()
        self.answer = self.hero["localized"].lower()
        self.attempts = 0
        self.hints_used = 0
        # Глубокий промпт: герой, без текста, без иконок предметов, только персонаж
        base = self.hero.get('image_prompt','dota 2 hero')
        detailed = (
            f"{base}, "
            f"dota 2 hero portrait, game character art, highly detailed, "
            f"centered hero only, no item, no icon, no text, no watermark, "
            f"dark background, cinematic lighting, 4k"
        )
        self.image_url = f"https://image.pollinations.ai/prompt/{detailed}?width=512&height=768&nologo=true&enhance=true&seed={random.randint(1,999999)}"

    def start_text(self):
        return (
            f"🖼️ <b>ГЕРОЙ ПО АРТУ</b>\n\n"
            f"Нейросеть нарисовала героя Доты. Кто это?\n"
            f"Картинка ниже 👇"
        )

    def get_hint(self):
        self.hints_used+=1
        return f"💡 Роль: {self.hero.get('role','')}, на {self.hero['localized'][0].upper()}..."

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts += 1
        if self.hero["name"].lower() in t or self.hero["localized"].lower() in t:
            return True, f"🎉 Это <b>{self.hero['localized']}</b>!"
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class DotaVoiceGame:
    def __init__(self, hero=None):
        self.hero = hero or pick_hero()
        self.answer = self.hero["localized"].lower()
        import random
        replicas = self.hero.get("replicas", ["Свежее мясо!"])
        self.replica = random.choice(replicas)
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return (
            f"🎙️ <b>ГЕРОЙ ПО ГОЛОСУ</b>\n\n"
            f"Сейчас пришлю голосовое с репликой героя!\n"
            f"Слушай и угадывай."
        )

    def get_hint(self):
        self.hints_used+=1
        return f"💡 Роль: {self.hero.get('role','')}, фраза начинается на {self.replica[0]}..."

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts += 1
        if self.hero["name"].lower() in t or self.hero["localized"].lower() in t:
            return True, f"🎉 Да! Это <b>{self.hero['localized']}</b>: \"{self.replica}\""
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class DotaItemGame:
    def __init__(self, hero=None):
        from .item import DotaItemGame as ItemGame
        self._inner = ItemGame()
        self.hero = {"localized": self._inner.answer, "name": self._inner.answer_en}
        self.answer = self._inner.answer
        self.image_url = self._inner.image_url
        self.data = self._inner.data
        self.attempts = 0
        self.hints_used = 0

    def start_text(self):
        return self._inner.start_text()

    def get_hint(self):
        return self._inner.get_hint()

    def check_guess(self, text: str):
        return self._inner.check_guess(text)
