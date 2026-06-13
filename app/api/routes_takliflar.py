"""Agent takliflari va monitoring endpointlar."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import AgentTaklif
from app.api.schemas import (
    AgentTaklifOut, SummaryOut, LatencyOut, TopMashinaOut,
)
from app.monitoring.metrics import (
    get_summary, get_latency_stats, get_top_mashinalar,
)


router = APIRouter(prefix="/takliflar", tags=["takliflar"])


@router.get("/", response_model=list[AgentTaklifOut])
def list_takliflar(
    zapros_id: int | None = None,
    mashina_id: int | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Agent takliflari ro'yxati."""
    q = db.query(AgentTaklif)
    if zapros_id is not None:
        q = q.filter(AgentTaklif.zapros_id == zapros_id)
    if mashina_id is not None:
        q = q.filter(AgentTaklif.mashina_id == mashina_id)
    return q.order_by(AgentTaklif.created_at.desc()).offset(skip).limit(limit).all()


# ===== MONITORING =====

mon_router = APIRouter(prefix="/monitoring", tags=["monitoring"])


@mon_router.get("/summary", response_model=SummaryOut)
def summary(db: Session = Depends(get_db)):
    """Umumiy statistika."""
    return get_summary(db)


@mon_router.get("/latency", response_model=LatencyOut)
def latency(db: Session = Depends(get_db)):
    """Agent javob berish vaqti (sekundlarda)."""
    return get_latency_stats(db)


@mon_router.get("/top-mashinalar", response_model=list[TopMashinaOut])
def top_mashinalar(limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)):
    """Eng ko'p tavsiya qilingan mashinalar."""
    return get_top_mashinalar(db, limit=limit)
