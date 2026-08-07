from abc import ABC, abstractmethod
import random
import re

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
    attempts = 0
    while "".join(letters) == word and attempts < 10:
        random.shuffle(letters)
        attempts += 1
    return "".join(letters)

# === Новые хелперы для антиспама, русского и точки ===

def normalize_text(text: str) -> str:
    """Убирает пробелы, приводит к lower, убирает точку и пунктуацию в конце/начале"""
    if not text:
        return ""
    t = text.strip().lower()
    # Убираем обрамляющую пунктуацию . , ! ? : ; … " ' « » ( ) [ ] { }
    t = t.strip('.,!?:;……"\'«»()[]{}')
    # Внутри оставляем как есть, но убираем множественные пробелы
    t = re.sub(r'\s+', ' ', t)
    return t.strip()

def is_russian_text(text: str) -> bool:
    """Проверяет что текст содержит только русские буквы, цифры, пробел, дефис"""
    if not text:
        return False
    # Разрешаем кириллицу, пробел, дефис, цифры
    # Если есть латиница — не русский
    if re.search(r'[a-zA-Z]', text):
        return False
    # Должен содержать хотя бы одну кириллицу
    if not re.search(r'[а-яё]', text):
        # Для математики цифры ок, но для остальных игр требуем русские
        return False
    # Только разрешенные символы
    if re.search(r'[^а-яё0-9\s\-]', text):
        # Есть какие-то другие символы (эмодзи и тд) — не считаем русским
        # Но для проверки ответа эмодзи-игр мы не используем is_russian_text
        return False
    return True

def is_single_word(text: str) -> bool:
    """Одно слово без пробелов"""
    return ' ' not in text.strip() and len(text.strip()) > 0

def is_valid_guess_for_length(text: str, expected_len: int, allow_multi: bool = False) -> bool:
    """Проверяет что guess подходит под длину. Для квиза/wordle — строго одно слово нужной длины"""
    norm = normalize_text(text)
    if not norm:
        return False
    if not allow_multi:
        # Только одно слово
        if ' ' in norm:
            return False
        if len(norm) != expected_len:
            return False
    return True
