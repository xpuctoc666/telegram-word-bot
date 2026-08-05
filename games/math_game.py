import random
from ai_generator import generate_math_problem

class MathGame:
    def __init__(self, difficulty=1):
        prob = generate_math_problem(difficulty)
        self.question = prob["question"]
        self.answer = prob["answer"]
        self.attempts = 0

    def start_text(self):
        return (
            f"🧮 <b>МАТЕМАТИКА НА СКОРОСТЬ</b> ⚡\n\n"
            f"Решите: <b>{self.question}</b>\n\n"
            f"Кто первый напишет правильный ответ - получает балл!\n"
            f"У вас {60} секунд!"
        )

    def check_guess(self, text: str):
        t = text.strip().replace("= ?","").strip()
        # извлекаем число
        import re
        nums = re.findall(r"-?\d+", t)
        if not nums:
            return False, None
        self.attempts += 1
        # берем последнее число как ответ
        guess = nums[-1]
        if guess == self.answer:
            return True, f"⚡ Правильно! {self.question} {self.answer}"
        return False, None
