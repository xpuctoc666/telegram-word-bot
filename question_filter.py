"""
Фильтр слишком легких вопросов
"""
import re

def is_too_easy(question: str, answer: str) -> bool:
    q = question.lower().strip()
    a = answer.lower().strip()
    
    # Слишком короткий ответ
    if len(a) < 3:
        return True
    if len(a) > 25:
        return True
    
    # Слишком короткий вопрос
    if len(q) < 15:
        return True
    
    # Ответ прямо в вопросе
    # Убираем знаки препинания из вопроса для проверки
    q_clean = re.sub(r'[^a-zа-яё0-9 ]', ' ', q)
    q_words = set(q_clean.split())
    # Если ответ — одно из слов вопроса
    if a in q_words:
        return True
    # Если ответ содержится как подстрока в вопросе (без учета регистра)
    # Например: "ARK как расшифровывается?" -> "арк" в вопросе
    if a in q:
        # Дополнительно проверяем что это не случайное вхождение 2 букв в длинном слове
        # Ищем точное слово
        for word in re.findall(r'[A-Za-zА-Яа-яЁё0-9]{2,}', question):
            if word.lower() == a:
                return True
        # Если ответ >=4 букв и содержится как подстрока — тоже легко
        if len(a) >= 4 and a in q:
            return True
    
    # Вопросы типа "как расшифровывается" где ответ — аббревиатура в вопросе
    easy_patterns = [
        r'как расшифровывается',
        r'что означает аббревиатура',
        r'расшифруйте',
    ]
    for pat in easy_patterns:
        if re.search(pat, q):
            abbrs = re.findall(r'\b[A-ZА-Я]{2,5}\b', question)
            for abbr in abbrs:
                if abbr.lower() == a:
                    return True
            # Любой вопрос с "как расшифровывается" — подозрительно легкий
            return True
    
    # Фразы типа "Что такое X?" где X == ответ
    if re.match(r'^\s*что такое\s+[^\?]+\?\s*$', q):
        # Извлекаем X из "что такое X?"
        m = re.match(r'^\s*что такое\s+(.+?)\??\s*$', q)
        if m:
            x = m.group(1).strip()
            if x == a or a in x:
                return True
    
    return False

def is_good_question(question: str, answer: str) -> bool:
    return not is_too_easy(question, answer)

# Тесты
if __name__ == "__main__":
    tests = [
        ("Игра про выживание с динозаврами ARK как расшифровывается?", "арк", True),
        ("Столица Франции?", "париж", False),
        ("Как зовут толстого героя с крюком?", "пудж", False),
        ("Что такое GG?", "гг", True),
        ("ARK", "арк", True),
        ("2 в степени 10?", "1024", False), # 4 символа, но вопрос интересный, оставим
        ("Что такое Дота?", "дота", True),
        ("Герой который ворует заклинания как зовут?", "рубик", False),
    ]
    for q,a,expected_easy in tests:
        res = is_too_easy(q,a)
        print(f"{q} / {a} -> easy={res} expected={expected_easy} {'OK' if res==expected_easy else 'FAIL'}")
