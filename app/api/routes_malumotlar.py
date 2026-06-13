"""Malumotlar (mashinalar) uchun CRUD endpointlar."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Malumot
from app.api.schemas import MalumotCreate, MalumotUpdate, MalumotOut
from app.agent.tools import normalize_location


router = APIRouter(prefix="/mashinalar", tags=["mashinalar"])


@router.post("/", response_model=MalumotOut, status_code=201)
def create_mashina(payload: MalumotCreate, db: Session = Depends(get_db)):
    """
    Yangi mashina qo'shish.
    Agar latitude/longitude berilmagan bo'lsa, joriy_lokatsiya dan avtomatik normalizatsiya qilinadi.
    """
    if db.query(Malumot).filter(Malumot.mashina_raqami == payload.mashina_raqami).first():
        raise HTTPException(409, detail="Bu raqamli mashina allaqachon bor")

    data = payload.model_dump()
    if data.get("latitude") is None or data.get("longitude") is None:
        coord = normalize_location(data["joriy_lokatsiya"])
        if coord:
            data["latitude"], data["longitude"] = coord

    m = Malumot(**data)
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


@router.get("/", response_model=list[MalumotOut])
def list_mashinalar(
    status: str | None = Query(None, pattern="^(bosh|band)$"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Mashinalar ro'yxati. Status bo'yicha filtr qo'llash mumkin."""
    q = db.query(Malumot)
    if status:
        q = q.filter(Malumot.status == status)
    return q.order_by(Malumot.id.desc()).offset(skip).limit(limit).all()


@router.get("/{mashina_id}", response_model=MalumotOut)
def get_mashina(mashina_id: int, db: Session = Depends(get_db)):
    m = db.query(Malumot).filter(Malumot.id == mashina_id).first()
    if not m:
        raise HTTPException(404, detail="Mashina topilmadi")
    return m


@router.patch("/{mashina_id}", response_model=MalumotOut)
def update_mashina(mashina_id: int, payload: MalumotUpdate, db: Session = Depends(get_db)):
    m = db.query(Malumot).filter(Malumot.id == mashina_id).first()
    if not m:
        raise HTTPException(404, detail="Mashina topilmadi")

    updates = payload.model_dump(exclude_unset=True)
    # Agar lokatsiya o'zgarsa va koordinata berilmagan bo'lsa — qayta normalizatsiya
    if "joriy_lokatsiya" in updates and "latitude" not in updates and "longitude" not in updates:
        coord = normalize_location(updates["joriy_lokatsiya"])
        if coord:
            updates["latitude"], updates["longitude"] = coord

    for k, v in updates.items():
        setattr(m, k, v)
    db.commit()
    db.refresh(m)
    return m


@router.delete("/{mashina_id}", status_code=204)
def delete_mashina(mashina_id: int, db: Session = Depends(get_db)):
    m = db.query(Malumot).filter(Malumot.id == mashina_id).first()
    if not m:
        raise HTTPException(404, detail="Mashina topilmadi")
    db.delete(m)
    db.commit()
    return None
