"""
LangGraph asosidagi AI Agent.

Agentning ishlash bosqichlari:
  START
    -> normalize        : yuk_ortish_joyi ni koordinataga aylantirish
    -> check_norm       : muvaffaqiyatlimi? (conditional edge)
        -> ha  -> search        : bo'sh mashinalarni olish
        -> yo'q -> manual_queue : operatorga (END)
    -> distance         : har bir mashinaga Haversine masofa
    -> rank             : top N tartiblash
    -> save             : agent_takliflari ga yozish
    -> END
"""

from __future__ import annotations
from datetime import datetime
from typing import TypedDict, Optional

from langgraph.graph import StateGraph, START, END
from sqlalchemy.orm import Session

from app.agent.tools import normalize_location, haversine_km
from app.config import settings
from app.db.models import Malumot, AgentTaklif


# ===== AGENT STATE =====

class AgentState(TypedDict):
    """Agent ichida har bir nodedan node'ga uzatiladigan ma'lumotlar."""
    # Kiruvchi
    zapros_id: int
    zapros_yaratilgan_vaqti: datetime
    yuk_ortish_matn: str

    # Jarayonda to'ldiriladi
    koordinata: Optional[tuple[float, float]]
    nomzod_mashinalar: list[dict]   # [{id, raqami, lat, lng}]
    masofa_bilan: list[dict]        # [{id, raqami, masofa_km}]
    top_n: list[dict]               # yakuniy tavsiya

    # Natija
    holat: str  # "ok" / "norm_fail" / "no_vehicles"
    xato: Optional[str]


# ===== NODE LAR =====

def node_normalize(state: AgentState) -> AgentState:
    """Yuk ortish joyini koordinataga aylantirish."""
    text = state["yuk_ortish_matn"]
    coord = normalize_location(text)
    state["koordinata"] = coord
    if coord is None:
        state["holat"] = "norm_fail"
        state["xato"] = f"Lokatsiya aniqlanmadi: '{text}'"
    return state


def check_norm_edge(state: AgentState) -> str:
    """Shartli edge: normalizatsiya muvaffaqiyatlimi?"""
    return "manual_queue" if state["koordinata"] is None else "search"


def make_node_search(db: Session):
    """search node'i bazaga kirish kerakligi uchun closure."""
    def node_search(state: AgentState) -> AgentState:
        mashinalar = (
            db.query(Malumot)
            .filter(Malumot.status == "bosh")
            .filter(Malumot.latitude.isnot(None))
            .filter(Malumot.longitude.isnot(None))
            .all()
        )
        state["nomzod_mashinalar"] = [
            {
                "id": m.id,
                "raqami": m.mashina_raqami,
                "lat": m.latitude,
                "lng": m.longitude,
            }
            for m in mashinalar
        ]
        if not state["nomzod_mashinalar"]:
            state["holat"] = "no_vehicles"
            state["xato"] = "Bo'sh mashina topilmadi"
        return state
    return node_search


def node_distance(state: AgentState) -> AgentState:
    """Har bir mashinaga masofa hisoblash."""
    if not state["nomzod_mashinalar"] or state["koordinata"] is None:
        state["masofa_bilan"] = []
        return state

    lat, lng = state["koordinata"]
    with_dist = []
    for m in state["nomzod_mashinalar"]:
        d = haversine_km(lat, lng, m["lat"], m["lng"])
        if d <= settings.AGENT_MAX_RADIUS_KM:
            with_dist.append({**m, "masofa_km": round(d, 2)})

    state["masofa_bilan"] = with_dist
    return state


def node_rank(state: AgentState) -> AgentState:
    """Masofa bo'yicha tartiblab, top N tanlash."""
    sorted_list = sorted(state["masofa_bilan"], key=lambda x: x["masofa_km"])
    state["top_n"] = sorted_list[: settings.AGENT_TOP_N]
    if not state["top_n"]:
        state["holat"] = "no_vehicles"
        state["xato"] = "Radius ichida mashina topilmadi"
    return state


def make_node_save(db: Session):
    """save node — bazaga yozish uchun closure."""
    def node_save(state: AgentState) -> AgentState:
        if not state["top_n"]:
            return state

        taklif_vaqti = datetime.utcnow()
        for rank, m in enumerate(state["top_n"], start=1):
            db.add(AgentTaklif(
                zapros_id=state["zapros_id"],
                mashina_id=m["id"],
                zapros_yaratilgan_vaqti=state["zapros_yaratilgan_vaqti"],
                agent_taklif_bergan_vaqti=taklif_vaqti,
                rank=rank,
                masofa_km=m["masofa_km"],
            ))
        db.commit()
        state["holat"] = "ok"
        return state
    return node_save


def node_manual_queue(state: AgentState) -> AgentState:
    """Normalizatsiya bo'lmagan zaproslar uchun nuqta — bo'sh node."""
    return state


# ===== GRAPH QURISH =====

def build_agent(db: Session):
    """LangGraph agentini quradi va compile qiladi."""
    workflow = StateGraph(AgentState)

    workflow.add_node("normalize", node_normalize)
    workflow.add_node("search", make_node_search(db))
    workflow.add_node("distance", node_distance)
    workflow.add_node("rank", node_rank)
    workflow.add_node("save", make_node_save(db))
    workflow.add_node("manual_queue", node_manual_queue)

    workflow.add_edge(START, "normalize")
    workflow.add_conditional_edges(
        "normalize",
        check_norm_edge,
        {"search": "search", "manual_queue": "manual_queue"},
    )
    workflow.add_edge("search", "distance")
    workflow.add_edge("distance", "rank")
    workflow.add_edge("rank", "save")
    workflow.add_edge("save", END)
    workflow.add_edge("manual_queue", END)

    return workflow.compile()


def run_agent_for_zapros(
    db: Session,
    zapros_id: int,
    zapros_yaratilgan_vaqti: datetime,
    yuk_ortish_matn: str,
) -> AgentState:
    """Bitta zapros uchun agentni ishga tushirish."""
    agent = build_agent(db)
    initial: AgentState = {
        "zapros_id": zapros_id,
        "zapros_yaratilgan_vaqti": zapros_yaratilgan_vaqti,
        "yuk_ortish_matn": yuk_ortish_matn,
        "koordinata": None,
        "nomzod_mashinalar": [],
        "masofa_bilan": [],
        "top_n": [],
        "holat": "pending",
        "xato": None,
    }
    return agent.invoke(initial)
