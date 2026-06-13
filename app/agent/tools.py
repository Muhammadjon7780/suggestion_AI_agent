"""
Agent uchun yordamchi funksiyalar (tools):

1. haversine_km        - ikki koordinata orasidagi masofa
2. normalize_location  - matnni (lat, lng) ga aylantirish
   - avval lug'atdan qidiradi (tez, tekin)
   - keyin LLM fallback (agar OPENAI_API_KEY bor bo'lsa)
"""

from __future__ import annotations
import json
import math
import re
from typing import Optional

from app.config import settings
from app.data.uz_locations import UZ_LOCATIONS


# ===== HAVERSINE =====

EARTH_RADIUS_KM = 6371.0


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Yer sirti bo'yicha ikki nuqta orasidagi masofa (kilometrda).
    Haversine formulasi.
    """
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)

    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_KM * c


# ===== NORMALIZATSIYA =====

# GPS koordinata formati: "41.31, 69.24" yoki "41.31 69.24"
COORD_PATTERN = re.compile(
    r"(-?\d{1,3}\.\d+)\s*[,\s]\s*(-?\d{1,3}\.\d+)"
)


def _clean_text(text: str) -> str:
    """Matnni tozalash — kichik harf, ortiqcha bo'shliq."""
    return text.lower().strip()


def normalize_from_dict(text: str) -> Optional[tuple[float, float]]:
    """
    Lug'atdan qidirish.
    Avval to'liq mosligi tekshiriladi, keyin substring.
    """
    cleaned = _clean_text(text)

    # 1. To'liq moslik
    if cleaned in UZ_LOCATIONS:
        return UZ_LOCATIONS[cleaned]

    # 2. Substring (eng uzun moslikni tanlaymiz)
    matched_key = None
    for key in UZ_LOCATIONS:
        if key in cleaned:
            if matched_key is None or len(key) > len(matched_key):
                matched_key = key

    if matched_key:
        return UZ_LOCATIONS[matched_key]

    return None


def normalize_from_gps(text: str) -> Optional[tuple[float, float]]:
    """Matn ichida GPS koordinata bo'lsa, uni qaytaradi."""
    match = COORD_PATTERN.search(text)
    if match:
        lat, lng = float(match.group(1)), float(match.group(2))
        # Mantiqiy chegaralar
        if -90 <= lat <= 90 and -180 <= lng <= 180:
            return (lat, lng)
    return None


def normalize_with_llm(text: str) -> Optional[tuple[float, float]]:
    """
    LLM yordamida normalizatsiya.
    Faqat OPENAI_API_KEY bor bo'lsa ishlaydi.
    """
    if not settings.llm_enabled:
        return None

    try:
        from openai import OpenAI
        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        prompt = f"""Quyidagi matndan joy nomini aniqlab, uning taxminiy GPS koordinatasini qaytar.
Matn O'zbekistondagi shahar, tuman yoki viloyat haqida bo'lishi mumkin.

Matn: "{text}"

Faqat JSON formatida javob ber, boshqa hech narsa yozma:
{{"latitude": <son>, "longitude": <son>, "joy_nomi": "<aniqlangan joy>"}}

Agar joy aniqlanmasa: {{"latitude": null, "longitude": null, "joy_nomi": null}}"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            response_format={"type": "json_object"},
        )

        result = json.loads(response.choices[0].message.content)
        if result.get("latitude") is not None and result.get("longitude") is not None:
            return (float(result["latitude"]), float(result["longitude"]))
    except Exception as e:
        print(f"[LLM normalize error] {e}")

    return None


def normalize_location(text: str) -> Optional[tuple[float, float]]:
    """
    Bosh normalizatsiya funksiyasi. Bosqichlar:
    1. GPS koordinata bormi?
    2. Lug'atdan qidirish
    3. LLM fallback (key bo'lsa)
    """
    if not text:
        return None

    # 1. GPS
    coord = normalize_from_gps(text)
    if coord:
        return coord

    # 2. Lug'at
    coord = normalize_from_dict(text)
    if coord:
        return coord

    # 3. LLM
    coord = normalize_with_llm(text)
    if coord:
        return coord

    return None
