"""
FastAPI'siz to'liq demo.

Bu skript:
1. Bazani yaratadi
2. 50 ta mashina seed qiladi
3. 10 ta zapros yaratib, har biriga agentni ishga tushiradi
4. Natijalar bo'yicha statistika chiqaradi

Ishlatish:
    python -m scripts.run_demo
"""

import sys
import os
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import SessionLocal, engine, Base
from app.db.models import Zapros, Malumot, AgentTaklif
from app.agent.graph import run_agent_for_zapros
from app.monitoring.metrics import get_summary, get_latency_stats, get_top_mashinalar
from app.generator.zapros_generator import SAMPLE_LOCATIONS
from scripts.seed_data import seed


def run_demo():
    print("=" * 60)
    print("FREIGHT MATCHING AI AGENT — DEMO")
    print("=" * 60)

    # 1. Bazani yaratish
    Base.metadata.create_all(bind=engine)
    print("\n[1] Baza jadvallari yaratildi.")

    # 2. Seed
    seed()

    # 3. 10 ta zapros + agent
    print("\n[3] 10 ta zapros yaratib, agentni ishga tushiramiz...")
    db = SessionLocal()
    try:
        for i in range(10):
            ortish = random.choice(SAMPLE_LOCATIONS)
            tushirish = random.choice(SAMPLE_LOCATIONS)
            while tushirish == ortish:
                tushirish = random.choice(SAMPLE_LOCATIONS)

            z = Zapros(
                yuk_ortish_joyi=ortish,
                yuk_tushirish_joyi=tushirish,
                yuklash_sanasi=datetime.utcnow() + timedelta(days=random.randint(1, 7)),
            )
            db.add(z)
            db.commit()
            db.refresh(z)

            result = run_agent_for_zapros(
                db=db,
                zapros_id=z.id,
                zapros_yaratilgan_vaqti=z.created_at,
                yuk_ortish_matn=z.yuk_ortish_joyi,
            )
            status_icon = "✓" if result["holat"] == "ok" else "✗"
            print(f"  {status_icon} #{z.id:3d}  {ortish:25s} -> {tushirish:25s}  "
                  f"[{result['holat']}, top={len(result['top_n'])}]")
    finally:
        db.close()

    # 4. Statistika
    print("\n" + "=" * 60)
    print("STATISTIKA")
    print("=" * 60)
    db = SessionLocal()
    try:
        summary = get_summary(db)
        print("\n[Umumiy]")
        for k, v in summary.items():
            print(f"  {k:25s}: {v}")

        latency = get_latency_stats(db)
        print("\n[Latency (sekundlarda)]")
        for k, v in latency.items():
            print(f"  {k:25s}: {v}")

        top = get_top_mashinalar(db, limit=5)
        print("\n[Top-5 mashinalar]")
        for row in top:
            print(f"  {row['mashina_raqami']:12s} -> {row['taklif_soni']} ta taklif")
    finally:
        db.close()

    print("\n" + "=" * 60)
    print("DEMO TUGADI ✓")
    print("=" * 60)


if __name__ == "__main__":
    run_demo()
