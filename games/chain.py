import random
import os
import json
from .base import normalize_text, is_russian_text, is_single_word

# Загружаем большой словарь для проверки существования слов
DICTIONARY = set()

def load_dictionary():
    global DICTIONARY
    paths = ["chain_dict.txt", "words_ru.txt", "anagrams.json", "/home/user/telegram-word-bot/chain_dict.txt", "/home/user/telegram-word-bot/words_ru.txt"]
    for p in paths:
        try:
            if not os.path.exists(p):
                continue
            if p.endswith(".json"):
                data = json.loads(open(p, "r", encoding="utf-8").read())
                words = data.get("words", [])
                for w in words:
                    DICTIONARY.add(w.lower())
            else:
                with open(p, "r", encoding="utf-8") as f:
                    for line in f:
                        w = line.strip().lower()
                        if w:
                            DICTIONARY.add(w)
        except:
            pass
    # Если все равно пусто — минимальный набор
    if len(DICTIONARY) < 100:
        DICTIONARY.update(["арбуз","зебра","апельсин","носорог","город","дом","море","океан","пицца","кошка","собака","земля","огонь","вода","ветер","солнце","школа","книга","лампа","ночь","утро","вечер","игра","чат","бот"])

load_dictionary()

class ChainGame:
    """
    Цепочка слов: арбуз -> зебра -> апельсин ...
    Фильтр на ьъы — слов на такую букву нет, берем предыдущую.
    Проверка по словарю, точка игнорируется.
    """
    def __init__(self, start_word=None, used=None, last_letter=None):
        if start_word is None:
            # Берем из словаря случайное
            if DICTIONARY:
                start_word = random.choice(list(DICTIONARY))
            else:
                start_word = "арбуз"
        self.last_word = normalize_text(start_word)
        self.last_letter = self._get_last_valid_letter(self.last_word)
        self.used = set(used or [self.last_word])
        self.score = 0

    def _get_last_valid_letter(self, word: str) -> str:
        # В русском нет слов на ь, ъ, ы, й — берем предпоследнюю
        # Также пропускаем если в конце несколько таких букв
        forbidden = {'ь','ъ','ы','й'}
        for c in reversed(word):
            if c not in forbidden:
                return c
        # если слово целиком из запрещенных (маловероятно) — возвращаем последнюю
        return word[-1] if word else 'а'

    def start_text(self):
        return (
            f"🔗 <b>ЦЕПОЧКА СЛОВ</b> 🔗\n\n"
            f"Я начинаю: <b>{self.last_word.upper()}</b>\n"
            f"Вам на букву: <b>{self.last_letter.upper()}</b>\n\n"
            f"Правила: одно слово на русском, без точки и пробелов. "
            f"Нельзя повторяться и выдумывать несуществующие слова — проверяю по словарю {len(DICTIONARY)} слов. "
            f"Если слово кончается на Ь, Ъ, Ы, Й — беру предпоследнюю букву, т.к. слов на Ь нет.\n"
            f"Таймер 15 мин — если молчат, цепочка сбрасывается.\n"
            f"Пишите в чат!"
        )

    def check_guess(self, text: str):
        # Нормализация: убирает точку, пробелы, приводит к lower
        t = normalize_text(text)
        if not t:
            # Точка "." после нормализации станет "" — игнорируем, не просим на "."
            return False, None
        if not is_single_word(t):
            return False, None
        if not is_russian_text(t):
            return False, None
        if len(t) < 2:
            return False, None

        # Проверка по словарю — существует ли слово
        if t not in DICTIONARY:
            return False, f"❌ Слова <b>{t.upper()}</b> нет в словаре! Придумай другое на <b>{self.last_letter.upper()}</b>"

        if t in self.used:
            return False, f"❌ Слово <b>{t.upper()}</b> уже было! Нужно другое на <b>{self.last_letter.upper()}</b>"
        if t[0] != self.last_letter:
            return False, f"❌ Нужно на букву <b>{self.last_letter.upper()}</b>, а не <b>{t[0].upper()}</b>"

        # Валидно
        self.used.add(t)
        self.last_word = t
        self.last_letter = self._get_last_valid_letter(t)
        self.score += 1
        return True, f"✅ <b>{t.upper()}</b> принято! Следующая буква: <b>{self.last_letter.upper()}</b>"
