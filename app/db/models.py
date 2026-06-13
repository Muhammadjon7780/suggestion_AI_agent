"""
Database modellari — 3 ta asosiy jadval:

1. zaproslar          - yuk tashish buyurtmalari
2. malumotlar         - transport vositalari (mashinalar)
3. agent_takliflari   - agent tavsiyalari va monitoring logi
"""

from sqlalchemy import (
    Column, Integer, String, DateTime, Float,
    ForeignKey, Index, func
)
from sqlalchemy.orm import relationship
from app.db.database import Base


class Zapros(Base):
    """Yuk tashish buyurtmasi."""
    __tablename__ = "zaproslar"

    id = Column(Integer, primary_key=True, index=True)
    yuk_ortish_joyi = Column(String(500), nullable=False)
    yuk_tushirish_joyi = Column(String(500), nullable=False)
    yuklash_sanasi = Column(DateTime, nullable=False)

    created_at = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    takliflar = relationship("AgentTaklif", back_populates="zapros", cascade="all, delete-orphan")


class Malumot(Base):
    """Transport vositasi (mashina)."""
    __tablename__ = "malumotlar"

    id = Column(Integer, primary_key=True, index=True)
    mashina_raqami = Column(String(20), unique=True, nullable=False, index=True)
    joriy_lokatsiya = Column(String(500), nullable=False)

    # Normalizatsiyadan keyingi koordinatalar (matching uchun)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    # bosh / band
    status = Column(String(20), default="bosh", nullable=False, index=True)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    takliflar = relationship("AgentTaklif", back_populates="mashina")


class AgentTaklif(Base):
    """Agent tomonidan berilgan tavsiya va monitoring ma'lumotlari."""
    __tablename__ = "agent_takliflari"

    id = Column(Integer, primary_key=True, index=True)
    zapros_id = Column(Integer, ForeignKey("zaproslar.id"), nullable=False, index=True)
    mashina_id = Column(Integer, ForeignKey("malumotlar.id"), nullable=False, index=True)

    zapros_yaratilgan_vaqti = Column(DateTime, nullable=False)
    agent_taklif_bergan_vaqti = Column(DateTime, nullable=False)

    # Tahlil uchun qo'shimcha: nechanchi o'rinda va qancha masofa
    rank = Column(Integer, nullable=False, default=1)
    masofa_km = Column(Float, nullable=True)

    created_at = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    zapros = relationship("Zapros", back_populates="takliflar")
    mashina = relationship("Malumot", back_populates="takliflar")


# Composite index — zapros bo'yicha takliflarni rank tartibida tez olish uchun
Index("ix_taklif_zapros_rank", AgentTaklif.zapros_id, AgentTaklif.rank)
