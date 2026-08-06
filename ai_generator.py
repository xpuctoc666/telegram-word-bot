"""
AI генератор - Pollinations бесплатно без ключа
"""
import os
import json
import random
import requests
from typing import Optional
import config

def _pollinations_generate(prompt: str) -> Optional[str]:
    try:
        import urllib.parse
        encoded = urllib.parse.quote(prompt)
        # Используем GET с ? - Pollinations любит так
        url = f"https://text.pollinations.ai/{encoded}?model=openai"
        resp = requests.get(url, timeout=20)
        if resp.status_code == 200 and len(resp.text) > 5:
            return resp.text.strip()
        # fallback без модели
        url2 = f"https://text.pollinations.ai/{encoded}"
        resp2 = requests.get(url2, timeout=20)
        if resp2.status_code == 200:
            return resp2.text.strip()
    except Exception as e:
        print(f"Pollinations error: {e}")
    return None

def _openai_generate(prompt: str) -> Optional[str]:
    try:
        from openai import OpenAI
        if not config.OPENAI_API_KEY or config.OPENAI_API_KEY.startswith("123"):
            return None
        client = OpenAI(api_key=config.OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        print(f"OpenAI error: {e}")
        return None

def _groq_generate(prompt: str) -> Optional[str]:
    try:
        if not config.GROQ_API_KEY:
            return None
        headers = {"Authorization": f"Bearer {config.GROQ_API_KEY}", "Content-Type": "application/json"}
        data = {"model": "llama3-8b-8192", "messages": [{"role": "user", "content": prompt}], "max_tokens": 500}
        resp = requests.post("https://api.groq.com/openai/v1/chat/completions", json=data, headers=headers, timeout=20)
        if resp.status_code == 200:
            return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"Groq error: {e}")
    return None

def ai_generate(prompt: str) -> str:
    provider = config.AI_PROVIDER
    result = None
    if provider == "openai":
        result = _openai_generate(prompt)
    elif provider == "groq":
        result = _groq_generate(prompt)
    elif provider == "pollinations":
        result = _pollinations_generate(prompt)
    else:
        if config.OPENAI_API_KEY and not config.OPENAI_API_KEY.startswith("123"):
            result = _openai_generate(prompt)
        if not result and config.GROQ_API_KEY:
            result = _groq_generate(prompt)
        if not result:
            result = _pollinations_generate(prompt)
    return result or ""

def _extract_json(text: str) -> dict | None:
    try:
        start = text.find("{")
        end = text.rfind("}")+1
        if start!=-1 and end!=-1:
            return json.loads(text[start:end])
    except:
        pass
    return None

# === Генераторы ===

def generate_question(category: str = "общее") -> dict:
    from question_filter import is_too_easy
    prompts = {
        "dota2": "Придумай вопрос про Dota 2 для викторины. Формат JSON: {\"question\": \"...?\", \"answer\": \"одно слово\", \"category\": \"dota2\"} Вопрос должен требовать подумать, не слишком легкий, ответ не должен быть в вопросе, минимум 4 буквы.",
        "игры": "Придумай вопрос про видеоигры для викторины. Формат JSON: {\"question\": \"...?\", \"answer\": \"одно слово\", \"category\": \"игры\"} Не делай вопросов типа 'ARK как расшифровывается? ответ арк' или 'Что такое GG?'",
        "кино": "Придумай вопрос про кино. JSON: {\"question\": \"?\", \"answer\": \"одно слово\", \"category\": \"кино\"} Вопрос интересный, не очевидный.",
    }
    prompt = prompts.get(category, f"Придумай вопрос категории {category} для чат-викторины. JSON: {{\"question\": \"...\", \"answer\": \"одно слово\", \"category\": \"{category}\"}}")
    prompt += " Ответ 1-2 слова, 4-15 букв, вопрос интересный, не слишком легкий, ответ не должен содержаться в вопросе. Только JSON."

    for attempt in range(5):
        text = ai_generate(prompt)
        j = _extract_json(text) if text else None
        if j and "question" in j and "answer" in j:
            if not is_too_easy(j["question"], j["answer"]):
                j["category"]=category
                return j
    # фоллбек из файлов с фильтром
    try:
        paths = {
            "dota2": config.DOTA_QUESTIONS_PATH,
            "dota": config.DOTA_QUESTIONS_PATH,
            "игры": config.GAME_QUESTIONS_PATH,
            "game": config.GAME_QUESTIONS_PATH,
        }
        p = paths.get(category, config.QUESTIONS_FULL_PATH)
        with open(p, "r", encoding="utf-8") as f:
            qs = json.load(f)
            # фильтруем легкие
            qs = [q for q in qs if not is_too_easy(q.get("question",""), q.get("answer",""))]
            if qs:
                q = random.choice([x for x in qs if x.get("category")==category] or qs)
                if not is_too_easy(q["question"], q["answer"]):
                    return q
    except:
        pass
    fallback = {
        "dota2": {"question": "Герой с крюком который кричит Свежее мясо?", "answer": "пудж", "category": "dota2"},
        "игры": {"question": "Компания создавшая Доту 2 и CS:GO?", "answer": "valve", "category": "игры"},
    }
    return fallback.get(category, {"question": "Столица Франции город любви?", "answer": "париж", "category": category})

def generate_game_question() -> dict:
    return generate_question("игры")

def generate_emoji_puzzle(category: str = "фильмы") -> dict:
    prompts = {
        "фильмы": "Придумай загадку 'угадай фильм по эмодзи' JSON: {\"emojis\": \"🦁👑\", \"answer\": \"король лев\", \"hint\": \"мульт про льва\", \"category\": \"кино\"}",
        "игры": "Придумай загадку 'угадай видеоигру по эмодзи' JSON: {\"emojis\": \"🧱⛏️\", \"answer\": \"майнкрафт\", \"hint\": \"песочница\", \"category\": \"игры\"} Используй разные игры, не только майнкрафт.",
        "dota": "Придумай загадку 'угадай героя Dota 2 по эмодзи' JSON: {\"emojis\": \"🥩🪝\", \"answer\": \"Пудж\", \"hint\": \"толстяк\", \"category\": \"dota2\"}",
    }
    prompt = prompts.get(category, prompts["фильмы"]) + " 2-4 эмодзи, известный, не повторяйся. Только JSON."
    text = ai_generate(prompt)
    j = _extract_json(text) if text else None
    if j and "emojis" in j and "answer" in j:
        return j
    # фоллбек — большие пулы чтобы не было дублей 🧱⛏️
    fallbacks = {
        "фильмы": [
            {"emojis":"🦁👑","answer":"король лев","hint":"мульт про льва"},
            {"emojis":"🚢❄️💔","answer":"титаник","hint":"корабль айсберг"},
            {"emojis":"🧙‍♂️⚡👓","answer":"гарри поттер","hint":"мальчик волшебник"},
            {"emojis":"🕷️🧑","answer":"человек паук","hint":"супергерой"},
            {"emojis":"💍🌋👁️","answer":"властелин колец","hint":"кольцо"},
            {"emojis":"🚗💨🏁","answer":"форсаж","hint":"тачки"},
            {"emojis":"🦖🏝️","answer":"парк юрского периода","hint":"динозавры"},
            {"emojis":"👻🚫","answer":"охотники за привидениями","hint":"кто вызывать?"},
            {"emojis":"🧊👩❄️","answer":"холодное сердце","hint":"отпусти"},
            {"emojis":"⭐⚔️🚀","answer":"звездные войны","hint":"сила"},
        ],
        "игры": [
            {"emojis":"🧱⛏️","answer":"майнкрафт","hint":"кубы"},
            {"emojis":"🐦🔫","answer":"angry birds","hint":"злые птицы"},
            {"emojis":"🔵🦔💨","answer":"соник","hint":"еж синий"},
            {"emojis":"🍄👨‍🔧🏰","answer":"марио","hint":"водопроводчик"},
            {"emojis":"⚔️🧝‍♂️🗡️","answer":"ведьмак","hint":"геральт"},
            {"emojis":"🔫🐔🍳","answer":"cs go","hint":"шутер"},
            {"emojis":"🏰👑⚔️","answer":"clash of clans","hint":"кланы"},
            {"emojis":"🚗⚽","answer":"rocket league","hint":"футбол на тачках"},
            {"emojis":"🧟🔫🌆","answer":"left 4 dead","hint":"зомби"},
            {"emojis":"👨‍🚀🌕🎬","answer":"among us","hint":"предатель"},
            {"emojis":"🪓🌲🏚️","answer":"dota 2","hint":"моба"},
            {"emojis":"🎣🐟🌊","answer":"fishing simulator","hint":"рыбалка"},
            {"emojis":"🏎️💨🌃","answer":"need for speed","hint":"гонки"},
            {"emojis":"🧙‍♂️📖💍","answer":"skyrim","hint":"драконы"},
            {"emojis":"👾🛸","answer":"space invaders","hint":"ретро"},
        ],
        "dota": [
            {"emojis":"🥩🪝","answer":"Пудж","hint":"мясо"},
            {"emojis":"🧙‍♂️🔥❄️⚡️","answer":"Инвокер","hint":"10 заклинаний"},
            {"emojis":"❄️👩💎","answer":"Кристал Мейден","hint":"лед"},
            {"emojis":"🗡️😷🌪️","answer":"Джаггернаут","hint":"крутится"},
            {"emojis":"🔫👴🎯","answer":"Снайпер","hint":"дед с ружьем"},
            {"emojis":"🌍💥🐂","answer":"Эршейкер","hint":"трясет землю"},
            {"emojis":"⚡️🧔☁️","answer":"Зевс","hint":"бог грома"},
            {"emojis":"💣🤓💥","answer":"Течис","hint":"бабахает"},
        ],
    }
    pool = fallbacks.get(category, fallbacks["фильмы"])
    return random.choice(pool)

def generate_emoji_movie_puzzle() -> dict:
    return generate_emoji_puzzle("фильмы")

def generate_emoji_game_puzzle() -> dict:
    return generate_emoji_puzzle("игры")

def generate_dota_emoji_puzzle() -> dict:
    j = generate_emoji_puzzle("dota")
    return {
        "name": j["answer"].lower(),
        "localized": j["answer"],
        "emoji_puzzle": j["emojis"],
        "emoji_hint": j.get("hint","герой доты"),
        "replicas": [f"{j['answer']} в деле!"],
        "role": "Герой",
        "image_prompt": f"dota 2 {j['answer']} hero"
    }

def generate_dota_replica_puzzle() -> dict:
    prompt = """Придумай героя Dota 2 и его реплику JSON: {"localized": "Пудж", "name": "pudge", "replica": "Свежее мясо!", "role": "Танк"} Только JSON."""
    text = ai_generate(prompt)
    j = _extract_json(text) if text else None
    if j and "localized" in j:
        j.setdefault("name", j["localized"].lower())
        j.setdefault("role","")
        j.setdefault("emoji_puzzle","🎮")
        j.setdefault("image_prompt", f"dota 2 {j['localized']}")
        j.setdefault("replicas",[j.get("replica","")])
        return j
    try:
        with open(config.DOTA_HEROES_PATH, "r", encoding="utf-8") as f:
            return random.choice(json.load(f))
    except:
        return {"name":"pudge","localized":"Пудж","replicas":["Свежее мясо!"],"role":"Танк","emoji_puzzle":"🥩🪝","image_prompt":"pudge"}

def generate_movie_poster_data() -> dict:
    prompt = (
        "Придумай фильм для игры 'угадай по AI постеру'. "
        "Нужно: answer (название), hint (категория/жанр без названия, например 'катастрофа в океане' НЕ пиши название в hint), "
        "genre, year, poster_prompt (детальный промпт для постера: 'huge ocean liner iceberg romantic, no text, no title, dramatic, cinematic, 4k'). "
        "Важно: hint и poster_prompt не должны содержать название фильма. "
        "JSON: {\"answer\": \"Титаник\", \"hint\": \"катастрофа в океане\", \"genre\": \"драма\", \"year\": \"1997\", \"poster_prompt\": \"huge ship sinking, romantic couple silhouette, iceberg, dramatic, no text\"} Только JSON."
    )
    text = ai_generate(prompt)
    j = _extract_json(text) if text else None
    if j and "answer" in j:
        # Убираем название из hint если AI вставил
        ans = j["answer"].lower()
        if ans in j.get("hint","").lower():
            j["hint"] = f"жанр {j.get('genre','')} {j.get('year','')}"
        j.setdefault("poster_prompt", f"movie poster {j['answer']}, cinematic, no text")
        return j
    return {"answer":"Титаник","hint":"катастрофа в океане, любовь","genre":"драма","year":"1997","poster_prompt":"huge ocean liner iceberg romantic dramatic movie poster, no text, no title"}

def generate_movie_music_data() -> dict:
    prompt = """Придумай фильм для игры 'угадай по саундтреку' JSON: {"answer": "Интерстеллар", "hint": "космос, орган, Ханс Циммер", "quote": "Мы должны выходить за пределы", "music_desc": "мелодия на органе, космос, эпик"} Важно: hint без названия фильма. Только JSON."""
    text = ai_generate(prompt)
    j = _extract_json(text) if text else None
    if j and "answer" in j:
        ans = j["answer"].lower()
        if ans in j.get("hint","").lower():
            j["hint"] = j.get("genre","космос")
        return j
    return {"answer":"Интерстеллар","hint":"космос, Циммер, орган","quote":"Любовь — единственное, что трансцендирует время","music_desc":"органная эпичная музыка"}

def generate_item_data(game: str = "dota") -> dict:
    prompt = (
        f"Придумай предмет из {game} для игры угадай по иконке. "
        f"Поля: answer (англ), localized (рус), hint (эффект без названия предмета, НЕ пиши название в hint! Например для блинк — 'резкий рывок вперед' а не 'телепорт блинк'), "
        f"cost, icon_prompt (детальный: 'dota 2 item icon, [item], flat UI icon, centered, black background, no character, no hero, no person, no face, no creature, high detail, no text, no watermark, game inventory style'). "
        f"JSON: {{\"answer\": \"Blink Dagger\", \"localized\": \"Блинк\", \"hint\": \"резкий рывок вперед\", \"cost\": \"2250\", \"icon_prompt\": \"dota 2 blink dagger item icon\"}} Только JSON, hint без названия."
    )
    text = ai_generate(prompt)
    j = _extract_json(text) if text else None
    if j and "answer" in j:
        ans = j["answer"].lower()
        loc = j.get("localized","").lower()
        hint = j.get("hint","")
        # чистим hint от названия
        if ans in hint.lower() or (len(loc)>=4 and loc in hint.lower()):
            j["hint"] = "дает мобильность, любим инициаторами"
        j.setdefault("localized", j["answer"])
        j.setdefault("icon_prompt", f"{game} {j['answer']} item icon")
        return j
    return {"answer":"Blink Dagger","localized":"Блинк","hint":"резкий рывок вперед","cost":"2250","icon_prompt":"dota 2 blink dagger item icon"}

def generate_true_false() -> dict:
    prompt = (
        "Придумай ОДНО интересное нетривиальное утверждение для игры Правда/Ложь. "
        "Категория: Dota 2, игры, кино, наука. "
        "НЕ делай слишком простых типа 'В Доте есть герой Пудж' или 'Солнце желтое'. "
        "Делай средней сложности: с цифрами, механиками, фактами. "
        "Пример хороших: 'Black King Bar дает 100% сопротивления магии на 10 секунд в первый раз', "
        "'В CS:GO AWP убивает в ногу с броней', 'Фильм Титаник получил 11 Оскаров'. "
        "Формат JSON: {\"statement\": \"...\", \"is_true\": true/false, \"explanation\": \"почему\"} Только JSON."
    )
    text = ai_generate(prompt)
    j = _extract_json(text) if text else None
    if j and "statement" in j and "is_true" in j:
        stmt = j["statement"].lower()
        # Фильтр слишком простых
        simple_phrases = ["есть герой пудж", "есть герой инвокер", "существует герой", "dota 2 это игра", "в доте есть"]
        if any(p in stmt for p in simple_phrases):
            # считаем слишком простым, пробуем еще раз или идем в фоллбек
            pass
        else:
            # проверка длины — слишком короткое тоже просто
            if len(j["statement"]) > 20:
                return j

    # Хардкор фоллбеки, не простые
    fallbacks = [
        {"statement": "Black King Bar в первый раз дает 10 секунд невосприимчивости к магии", "is_true": True, "explanation": "10/9/8/7/6/5 секунд по убыванию"},
        {"statement": "Aegis исчезает через 5 минут если его не использовать", "is_true": True, "explanation": "5 минут таймер"},
        {"statement": "В Доте 2 Roshan появляется в одной из двух ям случайно", "is_true": False, "explanation": "Всегда в одной, но меняет сторону"},
        {"statement": "В CS:GO урон от AWP в ногу с броней убивает", "is_true": False, "explanation": "86 урона в ногу"},
        {"statement": "Фильм Титаник получил 11 Оскаров", "is_true": True, "explanation": "Повторил рекорд Бен-Гура"},
        {"statement": "В Minecraft можно сделать невидимое зелье из морковки", "is_true": False, "explanation": "Нужна золотая морковь + ферментированный глаз"},
        {"statement": "Пудж может хуком вытащить союзника с помощью Aghanim's Shard", "is_true": True, "explanation": "Shard дает союзный хук"},
        {"statement": "В Доте 2 у Invoker 14 заклинаний", "is_true": False, "explanation": "10 заклинаний, 14 с Aghanim's"},
        {"statement": "Ульт Faceless Void останавливает время для всех кроме него на 6 секунд на 3 уровне", "is_true": True, "explanation": "Chronosphere 5/5.5/6"},
        {"statement": "Самый дорогой предмет в Доте 2 стоит 6800 золота", "is_true": False, "explanation": "Самый дорогой — 6200 (Heart, Rapier 5800)"},
    ]
    return random.choice(fallbacks)

def generate_alias_word(category="общее") -> str:
    if category in ["dota2","dota"]:
        try:
            with open(config.DOTA_HEROES_PATH, "r", encoding="utf-8") as f:
                h = random.choice(json.load(f))
            return h["localized"]
        except: pass
    prompt = f"Слово для Алиас категории {category}. Одно существительное, только слово."
    text = ai_generate(prompt)
    if text:
        w = text.split()[0].strip(".,!?:\"'").lower()
        if 2 <= len(w) <= 20:
            return w
    return random.choice(["кошка","пицца","пудж","аегис","рошан","майнкрафт","инвокер"])

def generate_math_problem(level=1):
    if level==1:
        a=random.randint(10,99); b=random.randint(2,20); op=random.choice(["*","+","-"])
        if op=="*": ans=a*b; q=f"{a} × {b} = ?"
        elif op=="+": ans=a+b; q=f"{a} + {b} = ?"
        else: ans=a-b; q=f"{a} - {b} = ?"
    else:
        a=random.randint(10,50); b=random.randint(2,20); c=random.randint(2,10)
        q=f"{a} + {b} × {c} = ?"; ans=a+b*c
    return {"question": q, "answer": str(ans)}

def generate_horoscope(sign: str, with_profanity: bool = True) -> str:
    mat_note = "Можно материться, жестко, смешно, как русский стендап 18+, с матами, про жизнь и игры." if with_profanity else "Без матов, но смешно и с подколами."
    # Делаем гороскоп связанным с играми / Дотой
    prompt = (
        f"Придумай шутливый гороскоп на сегодня для знака {sign}. {mat_note} "
        f"Свяжи с видеоиграми, Dota 2, CS:GO, MMR, Пудж, Рубик, варды, блинк, Aegis, тильт, клатч. "
        f"2-3 предложения, позитивный, с приколом, как будто для геймера. Только текст гороскопа."
    )
    text = ai_generate(prompt)
    if text and len(text) > 20:
        # чистим от лишних кавычек
        return text[:450].strip().strip('"')
    return f"Сегодня {sign} как Пудж — цепляй удачу крюком и не проеби Aegis. +25 MMR к жизни."

ZODIAC_SIGNS = ["Овен","Телец","Близнецы","Рак","Лев","Дева","Весы","Скорпион","Стрелец","Козерог","Водолей","Рыбы"]
def get_zodiac_for_user_id(user_id: int) -> str:
    return ZODIAC_SIGNS[user_id % len(ZODIAC_SIGNS)]
