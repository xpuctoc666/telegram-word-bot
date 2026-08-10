"""
Генератор картинок с фоллбеком и рандомными детальными промптами
1. HF (30k бесплатно) — лучше качество
2. Pollinations — бесплатно без лимита
Промпты теперь рандомные и покрывают все: игры, фильмы, сериалы, аниме, предметы
"""
import os
import random
import tempfile
import logging
import requests

import config

logger = logging.getLogger(__name__)

# Рандомные стили для разнообразия — чтобы не было одинаковых картинок
STYLES_CROCODILE = [
    "cute kawaii chibi style, pastel colors, white background, centered, flat vector, soft shading",
    "3d clay render style, Pixar style, soft lighting, white background, centered, ultra detailed",
    "pixel art style, 16-bit retro game asset, white background, centered, sharp",
    "watercolor painting style, soft brush strokes, white background, centered, artistic",
    "low poly 3d style, geometric, white background, centered, modern",
    "hand-drawn sketch doodle style, black outline, white background, centered, playful",
    "isometric 3d icon style, white background, centered, game asset",
    "origami paper style, folded paper, white background, centered, minimalistic"
]

STYLES_POSTER = [
    "epic cinematic movie poster, dramatic lighting, atmospheric, no text, no title, highly detailed, 4k, vibrant colors, trending on artstation",
    "minimalist symbolic movie poster, clever visual metaphor, no text, no title, artistic, 4k, award winning",
    "vintage retro 80s movie poster style, grainy, no text, no title, dramatic, highly detailed",
    "modern blockbuster poster style, IMAX, epic composition, no text, no title, 4k, ultra realistic",
    "dark moody thriller poster style, shadows, no text, no title, cinematic, high contrast",
    "bright colorful comedy poster style, cheerful, no text, no title, vibrant",
    "anime movie poster style, Studio Ghibli inspired, no text, no title, beautiful",
    "noir detective poster style, black and white with accent color, no text, mysterious"
]

STYLES_ITEM = [
    "glowing magical artifact, flat UI inventory icon design, centered, black background, sharp, high detail, game UI, crystal clear, no background clutter",
    "3d rendered game item, floating, glowing runes, dark background, cinematic lighting, ultra detailed, game asset",
    "pixel art item icon, 32x32 retro style, black background, sharp, nostalgic",
    "hand-painted stylized item icon, World of Warcraft style, black background, artistic, detailed",
    "isometric 3d item, golden light, black background, premium game loot style, highly detailed",
    "photorealistic item, studio lighting, black background, 4k, ultra sharp"
]

STYLES_HERO = [
    "epic fantasy character portrait, highly detailed armor and weapons, cinematic lighting, dark fantasy background, Dota 2 style, artstation trending, 4k",
    "splash art style, dynamic action pose, magical effects swirling, Dota 2 style, ultra detailed, vibrant",
    "chibi cute style, small hero, big head, kawaii, detailed, Dota 2, white background",
    "dark souls style, moody dark fantasy, grim, detailed, atmospheric, Dota 2 hero",
    "anime style hero, Studio Trigger inspired, sharp, colorful, Dota 2",
    "realistic 3d render, Unreal Engine 5, ultra detailed skin and armor, cinematic, Dota 2 hero"
]

STYLES_GAME = [
    "video game cover art, epic, no text, no title, highly detailed, 4k",
    "game screenshot style, in-game view, no UI, no text, immersive",
    "minimalist game logo interpretation, symbolic, no text, artistic"
]

NEGATIVE_COMMON = "no text, no title, no letters, no watermark, no logo, no credits, no tagline, no words, no signature, no username"

NEGATIVE_ITEM = f"{NEGATIVE_COMMON}, no character, no person, no hero, no face, no creature, no hands, no body, no people, no animal"

NEGATIVE_HERO = f"{NEGATIVE_COMMON}, no item, no icon, no other characters, no group, no crowd, solo hero only"

NEGATIVE_CROCODILE = f"{NEGATIVE_COMMON}, no person, no character, no human, no people, no face, no body, isolated single object only"

def _build_pollinations_url(prompt: str, width: int = 512, height: int = 512, seed: int = None, enhance: bool = True) -> str:
    import urllib.parse
    if seed is None:
        seed = random.randint(1, 999999)
    prompt = prompt.replace("\n", " ").strip()
    encoded = urllib.parse.quote(prompt[:1000])  # Pollinations лимит
    enhance_str = "true" if enhance else "false"
    return f"https://image.pollinations.ai/prompt/{encoded}?width={width}&height={height}&seed={seed}&nologo=true&enhance={enhance_str}"

def _generate_hf(prompt: str, width: int = 512, height: int = 512) -> str | None:
    token = os.getenv("HF_TOKEN") or getattr(config, "HF_TOKEN", "") or os.getenv("HUGGINGFACE_TOKEN", "")
    if not token:
        logger.info("HF_TOKEN not set, skip HF, use Pollinations")
        return None
    model = os.getenv("HF_MODEL", getattr(config, "HF_MODEL", "stabilityai/stable-diffusion-xl-base-1.0"))
    try:
        headers = {"Authorization": f"Bearer {token}"}
        payload = {"inputs": prompt}
        resp = requests.post(f"https://api-inference.huggingface.co/models/{model}", headers=headers, json=payload, timeout=90)
        if resp.status_code == 200:
            fd, path = tempfile.mkstemp(suffix=".png")
            os.close(fd)
            with open(path, "wb") as f:
                f.write(resp.content)
            if os.path.getsize(path) > 2048:
                logger.info(f"HF ok {model} size {os.path.getsize(path)}")
                return path
            else:
                logger.warning(f"HF too small: {resp.text[:300]}")
                try:
                    os.remove(path)
                except:
                    pass
                return None
        else:
            logger.warning(f"HF fail {resp.status_code}: {resp.text[:400]}")
            # Если модель загружается, HuggingFace возвращает 503 с estimated_time
            if resp.status_code == 503:
                logger.info("HF model loading, fallback to Pollinations for now")
            return None
    except Exception as e:
        logger.warning(f"HF exception: {e}")
        return None

def generate_image_with_fallback(prompt: str, width: int = 512, height: int = 512, seed: int = None) -> dict:
    # Сначала HF
    hf_path = _generate_hf(prompt, width, height)
    if hf_path:
        return {"type": "file", "path": hf_path, "prompt": prompt}
    # Фоллбек Pollinations — URL, не надо качать
    url = _build_pollinations_url(prompt, width, height, seed, enhance=True)
    return {"type": "url", "url": url, "prompt": prompt}

def get_detailed_prompt(game_type: str, data: dict) -> str:
    """
    Рандомный детальный промпт для КАЖДОЙ игры, покрывает все: игры, фильмы, сериалы, аниме, мульты
    """
    answer = (data.get("answer") or data.get("localized") or data.get("word") or "mystery").strip()
    hint = data.get("hint", "")
    genre = data.get("genre", "")
    year = data.get("year", "")
    role = data.get("role", "")
    # Рандомный стиль для разнообразия
    style_croco = random.choice(STYLES_CROCODILE)
    style_poster = random.choice(STYLES_POSTER)
    style_item = random.choice(STYLES_ITEM)
    style_hero = random.choice(STYLES_HERO)
    style_game = random.choice(STYLES_GAME)

    # Дополнительные рандомные детали чтобы не было одинаковых картинок
    random_details = random.choice([
        "ultra detailed, 4k, trending on artstation",
        "highly detailed, sharp focus, 8k, professional",
        "vibrant colors, dramatic lighting, cinematic",
        "soft lighting, cozy atmosphere, highly detailed",
        "epic composition, centered, masterpiece"
    ])

    if game_type == "movie_poster":
        # Фильмы и сериалы — универсальный постер
        base_film = data.get("poster_prompt", answer)
        return (
            f"Cinematic movie poster for '{answer}', {genre} film {year}, {hint}, {base_film}, "
            f"{style_poster}, {random_details}, "
            f"{NEGATIVE_COMMON}, no people names"
        )
    elif game_type == "dota_item":
        return (
            f"Game item icon of {answer}, {hint}, {data.get('localized','')} item, "
            f"{style_item}, {random_details}, {NEGATIVE_ITEM}"
        )
    elif game_type == "dota_image":
        return (
            f"Dota 2 hero {answer}, {role}, {hint}, "
            f"{style_hero}, {random_details}, {NEGATIVE_HERO}"
        )
    elif game_type == "crocodile":
        # Крокодил — любое слово, может быть игра, фильм, предмет, животное
        # Делаем универсальный промпт который покрывает все категории
        category_hint = ""
        if len(answer) <= 4:
            category_hint = "simple object"
        elif "игра" in hint.lower() or "game" in hint.lower():
            category_hint = "video game related object"
        elif "фильм" in hint.lower() or "movie" in hint.lower():
            category_hint = "movie related object"
        
        return (
            f"Illustration of {answer}, {hint}, {category_hint}, "
            f"{style_croco}, {random_details}, {NEGATIVE_CROCODILE}"
        )
    elif game_type in ["emoji_movie", "movie_music", "movie_quote"]:
        return (
            f"Movie poster for '{answer}', {hint}, {genre}, "
            f"{style_poster}, {random_details}, {NEGATIVE_COMMON}"
        )
    elif game_type in ["emoji_game", "game_emoji_ai"]:
        return (
            f"Video game icon for '{answer}', {hint}, {style_game}, "
            f"{random_details}, {NEGATIVE_COMMON}, no character, game logo style"
        )
    elif game_type in ["dota_emoji", "dota_replica", "dota_voice"]:
        return (
            f"Dota 2 hero {answer}, {role}, {hint}, "
            f"{style_hero}, {random_details}, {NEGATIVE_HERO}"
        )
    else:
        return f"{answer}, {hint}, {random.choice(STYLES_CROCODILE)}, {random_details}, {NEGATIVE_COMMON}"
