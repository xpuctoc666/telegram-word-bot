import random
import json

class DuelGame:
    """Дуэль: два игрока, кто первый отгадает 5 слов"""
    def __init__(self, words=None, players=None):
        if words is None:
            # загрузим вопросы
            try:
                with open("questions.json", "r", encoding="utf-8") as f:
                    qs = json.load(f)
                    words = [random.choice(qs)["answer"] for _ in range(5)]
            except:
                words = ["пицца","море","огонь","книга","питон"]
        self.words = [w.lower() for w in words[:5]]
        self.current_index = 0
        self.scores = {}
        if players:
            for p in players:
                self.scores[str(p)] = 0
        self.attempts = 0

    def current_word(self):
        if self.current_index < len(self.words):
            return self.words[self.current_index]
        return None

    def current_question_text(self):
        # Для дуэли нужен вопрос? Пока просто "Отгадай слово по подсказке"?
        # Будем показывать маску слова
        word = self.current_word()
        if not word:
            return None
        masked = " ".join(["▢" for _ in word])
        return f"Дуэльное слово {self.current_index+1}/{len(self.words)}: <code>{masked}</code> ({len(word)} букв)"

    def start_text(self, p1_name, p2_name):
        return (
            f"⚔️ <b>ДУЭЛЬ</b> ⚔️\n\n"
            f"{p1_name} VS {p2_name}\n\n"
            f"Правила: кто первый отгадает слово - получает балл. Всего {len(self.words)} слов. Кто наберет 3+ побеждает.\n"
            f"Пишите ответы в чат!\n\n"
            f"{self.current_question_text()}"
        )

    def check_guess(self, text: str, user_id: int):
        word = self.current_word()
        if not word:
            return False, None, True  # duel over
        t = text.lower().strip()
        if word in t or t == word:
            # correct
            self.scores[str(user_id)] = self.scores.get(str(user_id),0)+1
            self.current_index += 1
            if self.current_index >= len(self.words):
                return True, f"Слово угадано! Это было <b>{word.upper()}</b>", True
            else:
                next_word = self.current_word()
                masked = " ".join(["▢" for _ in next_word])
                return True, f"✅ <b>{word.upper()}</b> угадано!\nСледующее: <code>{masked}</code> ({len(next_word)} букв) — {self.current_index+1}/{len(self.words)}", False
        return False, None, False
