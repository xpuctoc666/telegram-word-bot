import random
from ai_generator import generate_item_data

class DotaItemGame:
    """Угадай предмет Доты по AI иконке"""
    def __init__(self, data=None):
        self.data = data or generate_item_data("dota")
        self.answer = self.data.get("localized","").lower() or self.data.get("answer","").lower()
        self.answer_en = self.data.get("answer","").lower()
        self.hint = self.data.get("hint","предмет доты")
        self.cost = self.data.get("cost","0")
        self.icon_prompt = self.data.get("icon_prompt", f"dota 2 item {self.answer}")
        self.image_url = f"https://image.pollinations.ai/prompt/{self.icon_prompt} game item icon?width=256&height=256&nologo=true&seed={random.randint(1,99999)}"
        self.attempts=0
        self.hints_used=0

    def start_text(self):
        return (
            f"🗡️ <b>УГАДАЙ ПРЕДМЕТ ДОТЫ ПО ИКОНКЕ</b>\n\n"
            f"Я сгенерировал иконку предмета через нейронку!\n"
            f"Картинка ниже 👇\n"
            f"Подсказка: {self.hint}, цена ~{self.cost}\n"
            f"Очки: 15 база, -2 подсказка"
        )

    def get_hint(self):
        self.hints_used+=1
        return f"Подсказка: {self.hint}, стоит {self.cost}, на {self.answer[0].upper()}..."

    def check_guess(self, text: str):
        t=text.lower().strip()
        self.attempts+=1
        possible = [self.answer, self.answer_en, self.data.get("localized","").lower(), self.data.get("answer","").lower()]
        for p in possible:
            if p and (p in t or t in p):
                return True, f"🎉 Это <b>{self.data.get('localized', self.answer).upper()} ({self.data.get('answer','')})</b>! {self.hint}"
        if self.attempts%2==0:
            return False, self.get_hint()
        return False, None

class GameItemGame(DotaItemGame):
    """Для других игр тоже"""
    def __init__(self, data=None):
        # можно генерить предмет любой игры
        super().__init__(data)
        if not data:
            # генерируем рандом игру
            from ai_generator import generate_item_data
            self.data = generate_item_data(random.choice(["dota","minecraft","cs go","valorant"]))
            self.answer = self.data.get("localized","").lower() or self.data.get("answer","").lower()
            self.answer_en = self.data.get("answer","").lower()
            self.hint = self.data.get("hint","предмет")
            self.cost = self.data.get("cost","?")
            self.icon_prompt = self.data.get("icon_prompt","game item icon")
            self.image_url = f"https://image.pollinations.ai/prompt/{self.icon_prompt} game item icon?width=256&height=256&nologo=true&seed={random.randint(1,99999)}"
