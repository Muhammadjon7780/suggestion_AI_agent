"""
FastAPI ilovasi — barcha endpointlar va background scheduler shu yerda
ulanadi.

Ishga tushirish:
    uvicorn app.main:app --reload

Swagger UI:    http://localhost:8000/docs
Redoc:         http://localhost:8000/redoc
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler

from app.config import settings
from app.db.database import engine, Base
from app.api.routes_zaproslar import router as zaproslar_router
from app.api.routes_malumotlar import router as malumotlar_router
from app.api.routes_takliflar import router as takliflar_router, mon_router
from app.generator.zapros_generator import start_generator


scheduler = BackgroundScheduler(daemon=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    Base.metadata.create_all(bind=engine)
    print("[APP] Baza jadvallari tayyor.")
    scheduler.start()
    if settings.GENERATOR_ENABLED:
        start_generator(scheduler)
        print("[APP] Avto-generator yoqildi.")
    else:
        print("[APP] Avto-generator o'chiq (GENERATOR_ENABLED=false).")
    yield
    # Shutdown
    scheduler.shutdown(wait=False)
    print("[APP] Scheduler to'xtatildi.")


app = FastAPI(
    title="Freight Matching AI Agent",
    description="Yuk tashish zaproslarini AI agent bilan avtomatik matching tizimi",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(zaproslar_router)
app.include_router(malumotlar_router)
app.include_router(takliflar_router)
app.include_router(mon_router)


@app.get("/", tags=["root"])
def root():
    return {
        "name": "Freight Matching AI Agent",
        "docs": "/docs",
        "endpoints": {
            "zaproslar": "/zaproslar",
            "mashinalar": "/mashinalar",
            "takliflar": "/takliflar",
            "monitoring": "/monitoring/summary",
        },
        "generator_enabled": settings.GENERATOR_ENABLED,
        "llm_enabled": settings.llm_enabled,
    }
