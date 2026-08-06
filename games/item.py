import random
from ai_generator import generate_item_data

class DotaItemGame:
    """Угадай предмет Доты по AI иконке — глубокий промпт, без палевных подсказок"""
    def __init__(self, data=None):
        self.data = data or generate_item_data("dota")
        self.answer = self.data.get("localized","").lower() or self.data.get("answer","").lower()
        self.answer_en = self.data.get("answer","").lower()
        self.hint = self.data.get("hint","предмет доты")
        self.cost = self.data.get("cost","?")
        # Глубокий промпт для иконки: только предмет, без персонажей
        base_prompt = self.data.get("icon_prompt", f"dota 2 item {self.answer}")
        # Улучшаем промпт чтобы не генерило персонажей как на скрине
        detailed_prompt = (
            f"{base_prompt}, "
            f"dota 2 item icon only, game inventory icon, "
            f"flat design, centered, black background, "
            f"no character, no person, no hero, no face, no creature, "
            f"high detail, sharp, UI icon style, no text, no watermark"
        )
        self.icon_prompt = detailed_prompt
        self.image_url = f"https://image.pollinations.ai/prompt/{detailed_prompt}?width=512&height=512&nologo=true&enhance=true&seed={random.randint(1,999999)}"
        self.attempts=0
        self.hints_used=0

    def start_text(self):
        # Первый пост БЕЗ явных подсказок, только картинка
        return (
            f"🗡️ <b>УГАДАЙ ПРЕДМЕТ ДОТЫ ПО ИКОНКЕ</b>\n\n"
            f"Нейросеть сгенерила иконку предмета. Без людей и героев, только предмет!\n"
            f"Картинка ниже 👇\n"
            f"Очки: 15 база, -2 за подсказку"
        )

    def get_hint(self):
        self.hints_used+=1
        # Прогрессивные подсказки, не палят сразу название
        if self.hints_used == 1:
            return f"💡 Подсказка 1: цена около {self.cost} золота"
        elif self.hints_used == 2:
            return f"💡 Подсказка 2: {self.hint}"
        else:
            return f"💡 Подсказка 3: начинается на {self.answer[0].upper()}, {len(self.answer)} букв"

    def check_guess(self, text: str):
        t=text.lower().strip()
        self.attempts+=1
        possible = [self.answer, self.answer_en, self.data.get("localized","").lower(), self.data.get("answer","").lower()]
        for p in possible:
            if p and len(p)>=3 and (p in t or t in p):
                return True, f"🎉 Это <b>{self.data.get('localized', self.answer).upper()} ({self.data.get('answer','')})</b>!"
        if self.attempts % 3 == 0:
            return False, self.get_hint()
        return False, None

class GameItemGame(DotaItemGame):
    def __init__(self, data=None):
        super().__init__(data)
        if not data:
            from ai_generator import generate_item_data
            self.data = generate_item_data(random.choice(["dota","minecraft","cs go","valorant"]))
            self.answer = self.data.get("localized","").lower() or self.data.get("answer","").lower()
            self.answer_en = self.data.get("answer","").lower()
            self.hint = self.data.get("hint","предмет")
            self.cost = self.data.get("cost","?")
            base = self.data.get("icon_prompt","game item icon")
            detailed = f"{base}, game item icon only, inventory icon, flat, no character, no person, black background, no text"
            self.icon_prompt = detailed
            self.image_url = f"https://image.pollinations.ai/prompt/{detailed}?width=512&height=512&nologo=true&enhance=true&seed={random.randint(1,999999)}"
