"""Agent uchun integration testlar — in-memory SQLite bilan."""

import pytest
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base
from app.db.models import Zapros, Malumot, AgentTaklif
from app.agent.graph import run_agent_for_zapros


@pytest.fixture
def db():
    """In-memory SQLite session."""
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


def _add_mashina(db, raqam, lokatsiya, lat, lng, status="bosh"):
    m = Malumot(
        mashina_raqami=raqam,
        joriy_lokatsiya=lokatsiya,
        latitude=lat,
        longitude=lng,
        status=status,
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


def _add_zapros(db, ortish, tushirish="Samarqand"):
    z = Zapros(
        yuk_ortish_joyi=ortish,
        yuk_tushirish_joyi=tushirish,
        yuklash_sanasi=datetime.utcnow() + timedelta(days=1),
    )
    db.add(z)
    db.commit()
    db.refresh(z)
    return z


class TestAgentFlow:
    def test_finds_closest_vehicle(self, db):
        # Toshkentda 1 ta mashina, Buxoroda 1 ta
        m1 = _add_mashina(db, "01A111AA", "Toshkent", 41.31, 69.24)
        m2 = _add_mashina(db, "01A222BB", "Buxoro", 39.77, 64.46)

        z = _add_zapros(db, "Toshkent")

        result = run_agent_for_zapros(db, z.id, z.created_at, z.yuk_ortish_joyi)

        assert result["holat"] == "ok"
        assert len(result["top_n"]) == 2
        # Eng yaqin — Toshkentdagi mashina
        assert result["top_n"][0]["id"] == m1.id
        # Mashina (41.31, 69.24) va lug'atdagi Toshkent (41.3111, 69.2797) orasidagi farq
        assert result["top_n"][0]["masofa_km"] < 10

    def test_skips_busy_vehicles(self, db):
        _add_mashina(db, "01A111AA", "Toshkent", 41.31, 69.24, status="band")
        m2 = _add_mashina(db, "01A222BB", "Samarqand", 39.65, 66.97, status="bosh")

        z = _add_zapros(db, "Toshkent")
        result = run_agent_for_zapros(db, z.id, z.created_at, z.yuk_ortish_joyi)

        # Faqat band bo'lmagan mashina chiqishi kerak
        assert len(result["top_n"]) == 1
        assert result["top_n"][0]["id"] == m2.id

    def test_no_vehicles(self, db):
        z = _add_zapros(db, "Toshkent")
        result = run_agent_for_zapros(db, z.id, z.created_at, z.yuk_ortish_joyi)
        assert result["holat"] == "no_vehicles"
        assert len(result["top_n"]) == 0

    def test_unknown_location_goes_manual(self, db):
        _add_mashina(db, "01A111AA", "Toshkent", 41.31, 69.24)
        z = _add_zapros(db, "QandaydirNomalumJoy12345")

        result = run_agent_for_zapros(db, z.id, z.created_at, z.yuk_ortish_joyi)
        assert result["holat"] == "norm_fail"
        assert result["koordinata"] is None

    def test_saves_to_database(self, db):
        _add_mashina(db, "01A111AA", "Toshkent", 41.31, 69.24)
        z = _add_zapros(db, "Toshkent")

        run_agent_for_zapros(db, z.id, z.created_at, z.yuk_ortish_joyi)

        takliflar = db.query(AgentTaklif).filter(AgentTaklif.zapros_id == z.id).all()
        assert len(takliflar) >= 1
        assert takliflar[0].rank == 1
        assert takliflar[0].masofa_km is not None

    def test_latency_is_positive(self, db):
        _add_mashina(db, "01A111AA", "Toshkent", 41.31, 69.24)
        z = _add_zapros(db, "Toshkent")

        run_agent_for_zapros(db, z.id, z.created_at, z.yuk_ortish_joyi)

        t = db.query(AgentTaklif).filter(AgentTaklif.zapros_id == z.id).first()
        latency = (t.agent_taklif_bergan_vaqti - t.zapros_yaratilgan_vaqti).total_seconds()
        assert latency >= 0
