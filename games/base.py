from abc import ABC, abstractmethod
import random

class BaseGame(ABC):
    type_name = "base"

    @abstractmethod
    def start_text(self) -> str:
        pass

    @abstractmethod
    def check_guess(self, text: str) -> tuple[bool, str]:
        """Возвращает (угадал ли, ответный текст для чата если нужно)"""
        pass

    def on_wrong_message(self) -> str:
        """Вызывается когда сообщение НЕ угадало, для подсказок"""
        return None

def mask_word(word: str, revealed_indices: list[int]) -> str:
    return " ".join([c.upper() if i in revealed_indices else "▢" for i, c in enumerate(word)])

def reveal_random_letter(word: str, revealed: list[int], count: int = 1) -> list[int]:
    unrevealed = [i for i in range(len(word)) if i not in revealed]
    if not unrevealed:
        return revealed
    to_reveal = random.sample(unrevealed, min(count, len(unrevealed)))
    revealed.extend(to_reveal)
    return revealed

def scramble_word(word: str) -> str:
    letters = list(word)
    random.shuffle(letters)
    # чтобы не получилось случайно то же слово
    attempts = 0
    while "".join(letters) == word and attempts < 10:
        random.shuffle(letters)
        attempts += 1
    return "".join(letters)
