"""
Гороскоп — теперь через нейронку, шутливый, про игры и Доту, с матами (если включено)
"""
import random
from ai_generator import generate_horoscope as ai_horoscope, get_zodiac_for_user_id, ZODIAC_SIGNS
import config

# Шаблоны с играми и Dota, с матами
GAME_HOROSCOPE_TEMPLATES = [
    "Овен, сегодня ты как Пудж — цепляешь всех своим крюком харизмы. Но не проеби момент, а то улетишь на фонтан. Играй агрессивно, но не фидь!",
    "{sign}, сегодня звезды говорят: не будь как Techies — не замини всю карту своими проблемами. Взорвешься сам. Сделай блинк вперед!",
    "{sign}, сегодня ты как Инвокер — у тебя 10 скиллов, но ты юзаешь только один. Проснись, блядь, у тебя же потенциал! Выучи новую комбу.",
    "{sign}, гороскоп для геймера: сегодня твой MMR вырастет, если не будешь тильтовать. Как только начнешь орать в чат — сразу -25. Держи себя в руках, чемпион.",
    "{sign}, сегодня идеальный день чтобы абузить мету жизни. Как в Доте — найди имбу и ебашь ей. Удача на твоей стороне, главное не проебать Aegis.",
    "{sign}, тебе сегодня выпало: критический урон по хейтерам x2. Любые долбоебы отлетают с крита. Пользуйся, пока баф висит.",
    "{sign} — сегодня ты саппорт своей жизни. Купи варды (забота о себе), поставь сентри (проверь окружение) и не забудь стакнуть лес (отложи бабки).",
    "{sign}, звезды в ахуе: ты сегодня как Рубик — воруешь чужую удачу и делаешь ее своей. Телекинез на бывшую/бывшего и воговоруй!",
    "{sign}, не будь как Лоу Приорити — не токсичь! Сегодня карма тебе за каждое 'ez' снимает по 5 очков. Будь няшкой, получишь +100 к удаче.",
    "{sign}, сегодня твой ульт готов. Как у Зевса — ебани молнией по всем делам сразу. Одна кнопка — и все враги (проблемы) получают урон. Юзай!",
    "{sign}, гороскоп говорит: сегодня дропнется что-то легендарное. То ли шмотка в Доте, то ли бабки в реале. Главное чекни инвентарь жизни.",
    "{sign}, сегодня ты как в CS:GO — надо делать клатч 1vs3 против дедлайнов. Не ссы, у тебя есть диффуза (кофе). Успеешь!",
    "{sign}, день как в Minecraft — копай глубже, строй выше. Но не копай прямо под собой, а то упадешь в лаву из бытовухи.",
]

GENERIC_TEMPLATES_WITH_MAT = [
    "Сегодня тебе пиздец как повезет, {sign}. Бабки придут, но ты их проебешь на радость. Зато секс будет.",
    "Звезды в ахуе: {sign} сегодня настолько охуенен, что даже начальство это заметило. Потребуй повышение.",
    "Слушай, {sign}, сегодня день откровений. Ты поймешь, что половина друзей — долбоебы. И это нормально.",
    "День такой — либо ты всех нахуй пошлешь, либо тебя. Пошли первым, не прогадаешь.",
]

def generate_funny_horoscope_for_user(user_id: int, first_name: str = "", include_profanity=True) -> str:
    sign = get_zodiac_for_user_id(user_id)
    # 80% через нейронку, 20% фоллбек
    if random.random() < 0.8:
        try:
            # Промпт для нейронки — шутливый, про игры, с матами если надо
            ai_text = ai_horoscope(sign, with_profanity=include_profanity)
            if ai_text and len(ai_text) > 20:
                return f"♈ <b>{sign}</b> для <b>{first_name or 'тебя'}</b>:\n{ai_text}"
        except Exception as e:
            print(f"Horoscope AI fail: {e}")

    # Фоллбек — наши игровые шаблоны
    tmpl = random.choice(GAME_HOROSCOPE_TEMPLATES)
    text = tmpl.format(sign=sign)
    return f"♈ <b>{sign}</b> для <b>{first_name or 'тебя'}</b>:\n{text}"

def build_morning_horoscope_message(chat_users) -> str:
    """Утренний гороскоп на всех — 08:00, через нейронку"""
    lines = ["🔮 <b>ИГРОВОЙ ГОРОСКОП НА СЕГОДНЯ (от нейронки)</b> 🎮\n"]
    for user in chat_users[:12]:
        user_id = user["user_id"]
        name = user["first_name"] or user["username"] or "Друг"
        sign = get_zodiac_for_user_id(user_id)
        # 70% AI, 30% шаблон
        if random.random() < 0.7:
            try:
                ai_text = ai_horoscope(sign, with_profanity=config.HOROSCOPE_WITH_PROFANITY)
                if not ai_text or len(ai_text) < 10:
                    raise ValueError("empty")
                lines.append(f"— <b>{name}</b> ({sign}): {ai_text}\n")
                continue
            except:
                pass
        tmpl = random.choice(GAME_HOROSCOPE_TEMPLATES)
        text = tmpl.format(sign=sign)
        lines.append(f"— <b>{name}</b> ({sign}): {text}\n")
    lines.append("\n<i>Личный: /horoscope • Генерится нейронкой Pollinations, бесплатно</i>")
    return "\n".join(lines)
