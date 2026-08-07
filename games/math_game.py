import random
from .base import normalize_text
from ai_generator import generate_math_problem
import re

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
            f"Кто первый напишет одно число — получает балл!\n"
            f"Точка в конце игнорируется."
        )

    def check_guess(self, text: str):
        t = normalize_text(text)
        # извлекаем число — только одно число, без слов
        nums = re.findall(r"-?\d+", t)
        if not nums:
            return False, None
        # требуем одно слово (число)
        if ' ' in t:
            return False, None
        self.attempts += 1
        guess = nums[-1]
        if guess == self.answer:
            return True, f"⚡ Правильно! {self.question} {self.answer}"
        return False, None
