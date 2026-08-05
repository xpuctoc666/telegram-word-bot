"""
TTS генератор для игры угадай по голосу - бесплатно через gTTS (Google)
Не требует моделей, легкий (5MB), работает на VPS 1GB
"""
import os
import random
import tempfile
import logging

logger = logging.getLogger(__name__)

def text_to_speech_file(text: str, lang: str = "ru") -> str | None:
    """
    Генерирует mp3 файл из текста через gTTS
    Возвращает путь к файлу или None если ошибка
    """
    try:
        from gtts import gTTS
        # gTTS не любит слишком длинный текст, режем до 300 символов
        text = text[:300].strip()
        if not text:
            return None
        # Создаем временный файл
        fd, path = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save(path)
        logger.info(f"TTS generated {path} for text {text[:50]}")
        return path
    except Exception as e:
        logger.error(f"TTS error: {e}")
        return None

def generate_dota_voice_file(replica: str) -> str | None:
    """Генерит голос для реплики героя Доты"""
    # Добавляем эффект для голоса? Пока просто текст
    # Можно добавить на английском если русская озвучка плохая
    return text_to_speech_file(replica, lang="ru")

def generate_movie_quote_voice(quote: str) -> str | None:
    """Генерит голос для цитаты из фильма"""
    return text_to_speech_file(quote, lang="ru")

def generate_movie_music_hint_voice(film_name: str) -> str | None:
    """Генерит голосовую подсказку для угадай фильм по музыке"""
    # Мы не можем слать копирайт музыку, но можем сказать описание
    hints = [
        f"Угадай фильм по саундтреку. Это музыка из фильма {film_name}. Ну почти. Какая мелодия тебе вспоминается?",
        f"Саундтрек из фильма {film_name}. Представь оркестр, эпик!",
        f"Музыка из {film_name}. Давай, вспоминай!",
    ]
    # Для игры мы не палим название в голосе, даем описание
    # Поэтому генерим нейтральную фразу
    neutral = f"Угадай фильм по музыке! Очень известный саундтрек. Подсказка: фильм начинается на {film_name[0]}"
    # Но для теста палим
    return text_to_speech_file(random.choice(hints), lang="ru")

def cleanup_file(path: str):
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except:
        pass
