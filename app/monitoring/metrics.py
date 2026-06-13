"""Monitoring va statistika funksiyalari."""

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.models import Zapros, Malumot, AgentTaklif


def get_summary(db: Session) -> dict:
    """Umumiy statistika."""
    total_zaproslar = db.query(func.count(Zapros.id)).scalar() or 0
    total_mashinalar = db.query(func.count(Malumot.id)).scalar() or 0
    bosh_mashinalar = db.query(func.count(Malumot.id)).filter(Malumot.status == "bosh").scalar() or 0
    total_takliflar = db.query(func.count(AgentTaklif.id)).scalar() or 0

    # Yagona tavsiya berilgan zaproslar soni
    matched_zaproslar = db.query(func.count(func.distinct(AgentTaklif.zapros_id))).scalar() or 0
    unmatched_zaproslar = total_zaproslar - matched_zaproslar

    return {
        "zaproslar_jami": total_zaproslar,
        "mashinalar_jami": total_mashinalar,
        "mashinalar_bosh": bosh_mashinalar,
        "takliflar_jami": total_takliflar,
        "matched_zaproslar": matched_zaproslar,
        "unmatched_zaproslar": unmatched_zaproslar,
    }


def get_latency_stats(db: Session) -> dict:
    """
    Latency statistikasi (sekundlarda):
    - min, max, o'rtacha
    - faqat rank=1 bo'lgan takliflar bo'yicha (har zapros uchun bittadan)
    """
    rows = (
        db.query(
            AgentTaklif.zapros_yaratilgan_vaqti,
            AgentTaklif.agent_taklif_bergan_vaqti,
        )
        .filter(AgentTaklif.rank == 1)
        .all()
    )

    if not rows:
        return {"count": 0, "min_sec": None, "max_sec": None, "avg_sec": None}

    latencies = [
        (r.agent_taklif_bergan_vaqti - r.zapros_yaratilgan_vaqti).total_seconds()
        for r in rows
    ]
    return {
        "count": len(latencies),
        "min_sec": round(min(latencies), 3),
        "max_sec": round(max(latencies), 3),
        "avg_sec": round(sum(latencies) / len(latencies), 3),
    }


def get_top_mashinalar(db: Session, limit: int = 10) -> list[dict]:
    """Eng ko'p tavsiya qilingan mashinalar."""
    rows = (
        db.query(
            Malumot.mashina_raqami,
            func.count(AgentTaklif.id).label("taklif_soni"),
        )
        .join(AgentTaklif, AgentTaklif.mashina_id == Malumot.id)
        .group_by(Malumot.id, Malumot.mashina_raqami)
        .order_by(func.count(AgentTaklif.id).desc())
        .limit(limit)
        .all()
    )
    return [{"mashina_raqami": r.mashina_raqami, "taklif_soni": r.taklif_soni} for r in rows]
