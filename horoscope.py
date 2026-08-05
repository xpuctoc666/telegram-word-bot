import random
from ai_generator import generate_horoscope, get_zodiac_for_user_id, ZODIAC_SIGNS
import config

# Если AI не сработал, шаблонные с матами
HOROSCOPE_TEMPLATES = [
    "Сегодня тебе пиздец как повезет, {sign}. Бабки придут, но ты их проебешь на радость. Зато секс будет.",
    "{sign}, сегодня не выебывайся сверх меры, звезды говорят: скромнее будь, а то получишь по ебалу кармой.",
    "Звезды в ахуе: {sign} сегодня настолько охуенен, что даже начальство это заметило. Потребуй повышение.",
    "{sign}, сегодня идеальный день чтобы послать всех нахуй и заняться собой. Иди в зал, выпей пива, поспи.",
    "Слушай, {sign}, сегодня день откровений. Ты поймешь, что половина твоих друзей — долбоебы. И это нормально.",
    "Гороскоп для {sign}: сегодня тебя ждет неожиданный перепихон или неожиданные деньги. В любом случае приятно.",
    "{sign}, звезды советуют сегодня не жрать говно и не общаться с говноедами. Детокс во всем.",
    "Сегодня {sign} будет в ударе. Буквально. Кто-то влюбится, кто-то даст пизды. Но эмоции будут.",
    "{sign} — твой счастливый цвет сегодня — цвет нихуя, потому что похуй. Делай что хочешь.",
    "Дорогой {sign}, сегодня вселенная говорит тебе: хватит ныть, иди ебашь. У тебя всё получится, хоть и через жопу."
]

def generate_funny_horoscope_for_user(user_id: int, first_name: str = "", include_profanity=True) -> str:
    sign = get_zodiac_for_user_id(user_id)
    try:
        # Пробуем через AI
        if config.HOROSCOPE_WITH_PROFANITY:
            ai_text = generate_horoscope(sign, with_profanity=include_profanity)
            if ai_text and len(ai_text) > 15:
                return f"♈ <b>{sign}</b> для <b>{first_name or 'тебя'}</b>:\n{ai_text}"
    except Exception as e:
        print(f"Horoscope AI fail: {e}")

    # Фоллбек
    tmpl = random.choice(HOROSCOPE_TEMPLATES)
    text = tmpl.format(sign=sign)
    return f"♈ <b>{sign}</b> для <b>{first_name or 'тебя'}</b>:\n{text}"

def build_morning_horoscope_message(chat_users) -> str:
    """Собирает сообщение на всех пользователей чата"""
    lines = ["☀️ <b>УТРЕННИЙ ГОРОСКОП НА СЕГОДНЯ</b> 🔮\n"]
    for user in chat_users[:15]: # ограничение чтобы не спамить
        user_id = user["user_id"]
        name = user["first_name"] or user["username"] or "Друг"
        sign = get_zodiac_for_user_id(user_id)
        tmpl = random.choice(HOROSCOPE_TEMPLATES)
        text = tmpl.format(sign=sign)
        lines.append(f"— <b>{name}</b> ({sign}): {text}\n")
    lines.append("\n<i>Хочешь личный гороскоп? Напиши /horoscope</i>")
    return "\n".join(lines)
