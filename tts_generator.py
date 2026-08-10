"""
TTS генератор для голосовых игр — бесплатно, легко для VPS 1GB
Пробует по очереди:
1. gTTS (Google) — 5MB, требует инет
2. espeak + ffmpeg — оффлайн, роботизированный, но работает без инета (apt install espeak)
3. Если все упало — возвращает None, бот отправит только текст
"""
import os
import random
import tempfile
import logging
import subprocess

logger = logging.getLogger(__name__)

def _gtts_generate(text: str, lang: str = "ru") -> str | None:
    try:
        from gtts import gTTS
        text = text[:300].strip()
        if not text:
            return None
        fd, path = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save(path)
        logger.info(f"gTTS ok {path}")
        return path
    except Exception as e:
        logger.warning(f"gTTS fail: {e}")
        return None

def _espeak_generate(text: str) -> str | None:
    """Оффлайн fallback через espeak + ffmpeg"""
    try:
        text = text[:300].strip()
        if not text:
            return None
        fd, wav_path = tempfile.mkstemp(suffix=".wav")
        os.close(fd)
        fd2, mp3_path = tempfile.mkstemp(suffix=".mp3")
        os.close(fd2)
        # espeak -v ru -s 130 -w /tmp/out.wav "text"
        # Проверяем есть ли espeak
        subprocess.run(["which", "espeak"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        subprocess.run(["espeak", "-v", "ru", "-s", "130", "-w", wav_path, text], timeout=10, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Конвертим wav -> mp3 через ffmpeg
        subprocess.run(["ffmpeg", "-y", "-i", wav_path, "-codec:a", "libmp3lame", "-qscale:a", "6", mp3_path],
                       timeout=10, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Чистим wav
        try:
            os.remove(wav_path)
        except:
            pass
        if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 100:
            logger.info(f"espeak ok {mp3_path}")
            return mp3_path
        return None
    except Exception as e:
        logger.warning(f"espeak fail: {e}")
        return None

def text_to_speech_file(text: str, lang: str = "ru") -> str | None:
    # Пробуем gTTS
    path = _gtts_generate(text, lang)
    if path and os.path.exists(path) and os.path.getsize(path) > 100:
        return path
    # Фоллбек espeak
    path = _espeak_generate(text)
    if path:
        return path
    logger.error("All TTS methods failed")
    return None

def cleanup_file(path: str):
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except:
        pass
