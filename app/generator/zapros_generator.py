"""
Zapros generatori.

APScheduler bilan 1-10 daqiqada bir marta tasodifiy zapros yaratadi.
Kuniga 400+ zapros chiqishi uchun GENERATOR_MIN_INTERVAL_SECONDS ni
60 (1 daqiqa) qilib qo'ying — bu o'rtacha 144 zapros/kun beradi.
400+ uchun esa min=10s, max=120s ishlatish mumkin.
"""

import random
from datetime import datetime, timedelta

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.config import settings
from app.data.uz_locations import ALL_LOCATION_KEYS, UZ_LOCATIONS
from app.db.database import SessionLocal
from app.db.models import Zapros
from app.agent.graph import run_agent_for_zapros


# Realistik joy nomlari — turli yozilish formatlari
SAMPLE_LOCATIONS = [
    "Toshkent", "Tashkent", "Тошкент шаҳри", "tosh.sh",
    "Samarqand", "Самарканд",
    "Buxoro", "Бухоро",
    "Andijon", "Андижон",
    "Farg'ona", "Фарғона",
    "Namangan",
    "Qarshi", "Карши",
    "Termiz",
    "Nukus",
    "Urganch",
    "Chirchiq",
    "Qo'qon",
    "Marg'ilon",
    "Jizzax",
    "Navoiy",
    "Guliston",
    "41.31, 69.24",   # GPS misol
    "39.65, 66.97",   # GPS misol
]


def _random_location_text() -> str:
    """Tasodifiy joy nomini tanlaydi."""
    return random.choice(SAMPLE_LOCATIONS)


def create_one_zapros() -> int | None:
    """
    Bitta zapros yaratadi va agentni darhol ishga tushiradi.
    Yaratilgan zapros ID sini qaytaradi.
    """
    db = SessionLocal()
    try:
        ortish = _random_location_text()
        tushirish = _random_location_text()
        while tushirish == ortish:
            tushirish = _random_location_text()

        z = Zapros(
            yuk_ortish_joyi=ortish,
            yuk_tushirish_joyi=tushirish,
            yuklash_sanasi=datetime.utcnow() + timedelta(days=random.randint(1, 7)),
        )
        db.add(z)
        db.commit()
        db.refresh(z)

        print(f"[GEN] Zapros #{z.id}: {ortish} -> {tushirish}")

        # Agentni darhol ishga tushiramiz
        result = run_agent_for_zapros(
            db=db,
            zapros_id=z.id,
            zapros_yaratilgan_vaqti=z.created_at,
            yuk_ortish_matn=z.yuk_ortish_joyi,
        )
        print(f"[AGENT] Zapros #{z.id} holat: {result['holat']}, "
              f"tavsiya soni: {len(result['top_n'])}")
        if result["xato"]:
            print(f"        Xato: {result['xato']}")

        return z.id
    except Exception as e:
        print(f"[GEN ERROR] {e}")
        db.rollback()
        return None
    finally:
        db.close()


def _next_run_seconds() -> int:
    """Keyingi zapros uchun tasodifiy interval (sekundlarda)."""
    return random.randint(
        settings.GENERATOR_MIN_INTERVAL_SECONDS,
        settings.GENERATOR_MAX_INTERVAL_SECONDS,
    )


def start_generator(scheduler: BackgroundScheduler) -> None:
    """
    Generatorni schedulerga qo'shadi.
    Har gal random intervalda navbatdagi zaprosni rejalashtirib boradi.
    """
    def _job():
        create_one_zapros()
        # Keyingi safarni qaytadan rejalashtiramiz (tasodifiy interval)
        next_sec = _next_run_seconds()
        scheduler.add_job(
            _job,
            trigger="date",
            run_date=datetime.utcnow() + timedelta(seconds=next_sec),
            id=f"zapros_gen_{datetime.utcnow().timestamp()}",
        )

    # Birinchi ishga tushirish
    first_delay = _next_run_seconds()
    scheduler.add_job(
        _job,
        trigger="date",
        run_date=datetime.utcnow() + timedelta(seconds=first_delay),
        id="zapros_gen_initial",
    )
    print(f"[GEN] Generator yoqildi. Birinchi zapros ~{first_delay}s ichida.")
