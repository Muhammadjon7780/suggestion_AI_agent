"""
Test ma'lumotlar bilan bazani to'ldirish.

Ishlatish:
    python -m scripts.seed_data

50 ta mashinani Uzbekistonning turli shaharlariga joylashtiradi.
"""

import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import SessionLocal, engine, Base
from app.db.models import Malumot
from app.data.uz_locations import UZ_LOCATIONS
from app.agent.tools import normalize_location


# Unikal shaharlar (ba'zi koordinatalar takrorlangani uchun set ishlatamiz)
UNIQUE_CITIES = {}
for name, coord in UZ_LOCATIONS.items():
    if coord not in UNIQUE_CITIES.values():
        UNIQUE_CITIES[name] = coord


def generate_plate(i: int) -> str:
    """01A123BC formatdagi raqam yaratadi."""
    region = f"{random.randint(1, 95):02d}"
    letter1 = random.choice("ABCEFGHJKLMNPRSTUVXYZ")
    nums = f"{random.randint(100, 999)}"
    letter2 = "".join(random.choices("ABCEFGHJKLMNPRSTUVXYZ", k=2))
    return f"{region}{letter1}{nums}{letter2}"


def seed():
    # Jadvallar mavjudligini ta'minlash
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        existing = db.query(Malumot).count()
        if existing > 0:
            print(f"[SEED] Bazada allaqachon {existing} ta mashina bor. To'xtadik.")
            return

        cities = list(UNIQUE_CITIES.keys())
        created = 0
        for i in range(50):
            city = random.choice(cities)
            coord = UZ_LOCATIONS[city]

            # Ba'zi mashinalar uchun atayin "iflos" matn yozamiz —
            # normalizatsiya sinovi uchun
            if i % 5 == 0:
                lokatsiya_matn = f"{city.capitalize()} sh."
            elif i % 7 == 0:
                lokatsiya_matn = f"{coord[0]:.4f}, {coord[1]:.4f}"  # GPS format
            else:
                lokatsiya_matn = city.capitalize()

            m = Malumot(
                mashina_raqami=generate_plate(i),
                joriy_lokatsiya=lokatsiya_matn,
                latitude=coord[0],
                longitude=coord[1],
                status="bosh",
            )
            db.add(m)
            created += 1

        db.commit()
        print(f"[SEED] {created} ta mashina yaratildi.")
    except Exception as e:
        print(f"[SEED ERROR] {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
