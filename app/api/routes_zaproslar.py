"""Zaproslar uchun CRUD endpointlar."""

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Zapros
from app.api.schemas import ZaprosCreate, ZaprosUpdate, ZaprosOut
from app.agent.graph import run_agent_for_zapros


router = APIRouter(prefix="/zaproslar", tags=["zaproslar"])


@router.post("/", response_model=ZaprosOut, status_code=201)
def create_zapros(payload: ZaprosCreate, run_agent: bool = True, db: Session = Depends(get_db)):
    """
    Yangi zapros yaratish.
    `run_agent=true` bo'lsa, agent darhol ishga tushiriladi.
    """
    z = Zapros(**payload.model_dump())
    db.add(z)
    db.commit()
    db.refresh(z)

    if run_agent:
        run_agent_for_zapros(
            db=db,
            zapros_id=z.id,
            zapros_yaratilgan_vaqti=z.created_at,
            yuk_ortish_matn=z.yuk_ortish_joyi,
        )

    return z


@router.get("/", response_model=list[ZaprosOut])
def list_zaproslar(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Zaproslar ro'yxati (eng yangilar birinchi)."""
    return (
        db.query(Zapros)
        .order_by(Zapros.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/{zapros_id}", response_model=ZaprosOut)
def get_zapros(zapros_id: int, db: Session = Depends(get_db)):
    z = db.query(Zapros).filter(Zapros.id == zapros_id).first()
    if not z:
        raise HTTPException(404, detail="Zapros topilmadi")
    return z


@router.patch("/{zapros_id}", response_model=ZaprosOut)
def update_zapros(zapros_id: int, payload: ZaprosUpdate, db: Session = Depends(get_db)):
    z = db.query(Zapros).filter(Zapros.id == zapros_id).first()
    if not z:
        raise HTTPException(404, detail="Zapros topilmadi")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(z, k, v)
    db.commit()
    db.refresh(z)
    return z


@router.delete("/{zapros_id}", status_code=204)
def delete_zapros(zapros_id: int, db: Session = Depends(get_db)):
    z = db.query(Zapros).filter(Zapros.id == zapros_id).first()
    if not z:
        raise HTTPException(404, detail="Zapros topilmadi")
    db.delete(z)
    db.commit()
    return None
