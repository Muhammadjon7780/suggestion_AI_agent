"""Pydantic schemalar — API request/response uchun."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


# ===== ZAPROS =====

class ZaprosBase(BaseModel):
    yuk_ortish_joyi: str = Field(..., min_length=1, max_length=500)
    yuk_tushirish_joyi: str = Field(..., min_length=1, max_length=500)
    yuklash_sanasi: datetime


class ZaprosCreate(ZaprosBase):
    pass


class ZaprosUpdate(BaseModel):
    yuk_ortish_joyi: Optional[str] = None
    yuk_tushirish_joyi: Optional[str] = None
    yuklash_sanasi: Optional[datetime] = None


class ZaprosOut(ZaprosBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None


# ===== MALUMOT (mashina) =====

class MalumotBase(BaseModel):
    mashina_raqami: str = Field(..., min_length=1, max_length=20)
    joriy_lokatsiya: str = Field(..., min_length=1, max_length=500)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    status: str = Field(default="bosh", pattern="^(bosh|band)$")


class MalumotCreate(MalumotBase):
    pass


class MalumotUpdate(BaseModel):
    mashina_raqami: Optional[str] = None
    joriy_lokatsiya: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    status: Optional[str] = None


class MalumotOut(MalumotBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None


# ===== AGENT TAKLIF =====

class AgentTaklifOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    zapros_id: int
    mashina_id: int
    zapros_yaratilgan_vaqti: datetime
    agent_taklif_bergan_vaqti: datetime
    rank: int
    masofa_km: Optional[float] = None
    created_at: datetime


# ===== MONITORING =====

class SummaryOut(BaseModel):
    zaproslar_jami: int
    mashinalar_jami: int
    mashinalar_bosh: int
    takliflar_jami: int
    matched_zaproslar: int
    unmatched_zaproslar: int


class LatencyOut(BaseModel):
    count: int
    min_sec: Optional[float] = None
    max_sec: Optional[float] = None
    avg_sec: Optional[float] = None


class TopMashinaOut(BaseModel):
    mashina_raqami: str
    taklif_soni: int
