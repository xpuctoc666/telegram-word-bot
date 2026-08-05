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
            {"name":"pudge","localized":"Пудж","emoji_puzzle":"🥩🪝","replicas":["Свежее мясо!"],"image_prompt":"pudge"}
        ]

def pick_hero():
    return random.choice(HEROES)

class DotaEmojiGame:
    def __init__(self, hero=None):
        self.hero = hero or pick_hero()
        self.answer = self.hero["localized"].lower()
        self.aliases = [self.hero["name"].lower(), self.hero["localized"].lower()] + [r.lower() for r in self.hero.get("replicas",[])][:1]
        self.emojis = self.hero.get("emoji_puzzle","🤷")
        self.hint = self.hero.get("emoji_hint","Герой Доты")
        self.attempts = 0
        self.image_url = f"https://image.pollinations.ai/prompt/{self.hero.get('image_prompt','dota 2 hero')}?width=512&height=512&nologo=true"

    def start_text(self):
        return (
            f"🎮 <b>УГАДАЙ ГЕРОЯ ДОТЫ ПО ЭМОДЗИ</b> 🧩\n\n"
            f"{self.emojis}\n\n"
            f"Подсказка: {self.hint}\n"
            f"Роль: {self.hero.get('role','')}\n\n"
            f"Пиши имя героя в чат!"
        )

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts += 1
        # проверка по всем алиасам
        possible = [self.hero["name"].lower(), self.hero["localized"].lower(), self.hero["name"], self.hero["localized"]]
        # также без пробелов
        for p in possible:
            if p in t or t in p:
                return True, f"🎉 Это <b>{self.hero['localized']} ({self.hero['name']})</b>! {self.emojis}"
        
        # проверка по частям имени
        if len(t) >= 3 and (t in self.hero["localized"].lower() or self.hero["localized"].lower() in t):
            return True, f"🎉 Да! {self.hero['localized']}!"
        
        if self.attempts % 3 == 0:
            return False, f"Подсказка: начинается на <b>{self.hero['localized'][0].upper()}</b>, {len(self.hero['localized'])} букв"
        return False, None

class DotaReplicaGame:
    def __init__(self, hero=None):
        self.hero = hero or pick_hero()
        self.answer = self.hero["localized"].lower()
        replicas = self.hero.get("replicas", ["Свежее мясо!"])
        self.replica = random.choice(replicas)
        self.attempts = 0

    def start_text(self):
        return (
            f"🔊 <b>УГАДАЙ ГЕРОЯ ПО ФРАЗЕ</b>\n\n"
            f"💬 \"<i>{self.replica}</i>\"\n\n"
            f"Какой герой это говорит в Доте 2?\n"
            f"Пиши в чат!"
        )

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts += 1
        if self.hero["name"].lower() in t or self.hero["localized"].lower() in t:
            return True, f"🎉 Правильно! Это <b>{self.hero['localized']}</b> говорит: \"{self.replica}\""
        if t == self.hero["localized"].lower()[:3]: # короткое
            pass
        if self.attempts % 2 == 0:
            return False, f"Не угадали. Подсказка: роль {self.hero.get('role','')}"
        return False, None

class DotaImageGame:
    def __init__(self, hero=None):
        self.hero = hero or pick_hero()
        self.answer = self.hero["localized"].lower()
        self.attempts = 0
        self.hints_used = 0
        self.image_url = f"https://image.pollinations.ai/prompt/{self.hero.get('image_prompt','dota 2 hero')} cartoon game art?width=512&height=512&nologo=true&seed={random.randint(1,9999)}"

    def start_text(self):
        return (
            f"🖼️ <b>УГАДАЙ ГЕРОЯ ПО КАРТИНКЕ</b>\n\n"
            f"Я сгенерировал картинку героя через нейронку (бесплатно, Pollinations).\n"
            f"Угадай кто это! Картинка ниже 👇\n"
            f"Подсказка: {self.hero.get('role','')}\n"
            f"Очки: 15 база, +5 за <10с"
        )

    def get_hint(self):
        self.hints_used+=1
        return f"Подсказка: роль {self.hero.get('role','')}, на {self.answer[0].upper()}..."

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
            f"🎙️ <b>УГАДАЙ ГЕРОЯ ПО ГОЛОСУ</b>\n\n"
            f"Сейчас пришлю голосовое с репликой героя!\n"
            f"Слушай и угадывай.\n"
            f"Текст реплики скрыт, но голос подскажет.\n"
            f"Подсказка: {self.hero.get('role','')}"
        )

    def get_hint(self):
        self.hints_used+=1
        return f"Подсказка: {self.replica[:2]}... роль {self.hero.get('role','')}, на {self.answer[0].upper()}"

    def check_guess(self, text: str):
        t = text.lower().strip()
        self.attempts += 1
        if self.hero["name"].lower() in t or self.hero["localized"].lower() in t:
            return True, f"🎉 Да! Это <b>{self.hero['localized']}</b> говорит: \"{self.replica}\""
        if self.attempts % 2 == 0:
            return False, self.get_hint()
        return False, None

class DotaItemGame:
    def __init__(self, hero=None):
        # Для совместимости, используем item.py логику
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
