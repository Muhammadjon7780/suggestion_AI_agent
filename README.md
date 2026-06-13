# Freight Matching AI Agent

Yuk tashish zaproslarini AI agent yordamida transport vositalariga avtomatik tavsiya qiluvchi tizim.

## Tizim nima qiladi?

1. **Avtomatik zapros generatori** har 1-10 daqiqada soxta yuk tashish buyurtmasi yaratadi (kuniga 400+ ta).
2. Har bir yangi zaprosga **LangGraph asosidagi AI agent** ishga tushadi:
   - Yuk ortish joyini koordinataga aylantiradi (lug'at + LLM fallback)
   - Bazadan bo'sh mashinalarni oladi
   - Haversine formula bilan masofalarni hisoblaydi
   - Eng yaqin top-5 mashinani tanlaydi
   - Natijani `agent_takliflari` jadvaliga yozadi
3. **FastAPI** orqali CRUD endpointlar va monitoring statistikasi.

## Loyiha strukturasi

```
freight_matching/
├── app/
│   ├── config.py              # Sozlamalar (.env dan o'qiydi)
│   ├── main.py                # FastAPI ilovasi
│   ├── db/
│   │   ├── database.py        # SQLAlchemy engine
│   │   └── models.py          # 3 ta jadval modeli
│   ├── data/
│   │   └── uz_locations.py    # Uzbekiston shaharlari lug'ati
│   ├── agent/
│   │   ├── tools.py           # Haversine, normalizatsiya
│   │   └── graph.py           # LangGraph agent
│   ├── generator/
│   │   └── zapros_generator.py
│   ├── api/
│   │   ├── schemas.py         # Pydantic schemalar
│   │   ├── routes_zaproslar.py
│   │   ├── routes_malumotlar.py
│   │   └── routes_takliflar.py
│   └── monitoring/
│       └── metrics.py
├── alembic/                   # Migration tizimi
├── scripts/
│   ├── seed_data.py           # Test mashinalar
│   └── run_demo.py            # FastAPI'siz demo
├── tests/
│   ├── test_tools.py
│   └── test_agent.py
├── requirements.txt
├── alembic.ini
└── .env.example
```

## Ishga tushirish — qadamma-qadam

### 1. Loyihani sozlash

```bash
cd freight_matching

# Virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# Kutubxonalarni o'rnatish
pip install -r requirements.txt

# .env faylini yaratish
cp .env.example .env
```

### 2. Bazani yaratish

Ikkita usul bor:

**A) Alembic bilan (production-style):**

```bash
alembic revision --autogenerate -m "initial tables"
alembic upgrade head
```

**B) To'g'ridan-to'g'ri SQLAlchemy bilan (tezroq, demo uchun):**

`scripts/run_demo.py` ni ishga tushirsangiz, baza avtomatik yaratiladi.

### 3. Demo — eng tez yo'l

FastAPI'siz hamma narsani sinab ko'rish uchun:

```bash
python -m scripts.run_demo
```

Bu skript:
- Bazani yaratadi
- 50 ta mashinani seed qiladi
- 10 ta zapros yaratib, har biriga agentni ishga tushiradi
- Statistika chiqaradi

Ko'rishingiz mumkin bo'lgan output:

```
============================================================
FREIGHT MATCHING AI AGENT — DEMO
============================================================

[1] Baza jadvallari yaratildi.
[SEED] 50 ta mashina yaratildi.

[3] 10 ta zapros yaratib, agentni ishga tushiramiz...
  ✓ #  1  Toshkent                  -> Samarqand                 [ok, top=5]
  ✓ #  2  Buxoro                    -> Andijon                   [ok, top=5]
  ✓ #  3  41.31, 69.24              -> Termiz                    [ok, top=5]
  ...

============================================================
STATISTIKA
============================================================
[Umumiy]
  zaproslar_jami           : 10
  mashinalar_jami          : 50
  takliflar_jami           : 50
  matched_zaproslar        : 10

[Latency (sekundlarda)]
  count                    : 10
  min_sec                  : 0.012
  avg_sec                  : 0.028
```

### 4. FastAPI ilovasini ishga tushirish

```bash
uvicorn app.main:app --reload
```

Endi tekshirish:
- **Swagger UI**: http://localhost:8000/docs
- **Redoc**: http://localhost:8000/redoc

Avto-generator yoqilgan bo'lsa, har 1-10 daqiqada yangi zapros yaratilib turadi.

### 5. Testlarni ishga tushirish

```bash
pip install pytest
pytest -v
```

## API endpointlar

### Zaproslar

| Method | URL | Tavsif |
|---|---|---|
| POST | `/zaproslar/` | Yangi zapros yaratish (agent darhol ishga tushadi) |
| GET | `/zaproslar/` | Ro'yxat (skip, limit) |
| GET | `/zaproslar/{id}` | Bittasini olish |
| PATCH | `/zaproslar/{id}` | Yangilash |
| DELETE | `/zaproslar/{id}` | O'chirish |

### Mashinalar

| Method | URL | Tavsif |
|---|---|---|
| POST | `/mashinalar/` | Mashina qo'shish (koordinata avto-normalize) |
| GET | `/mashinalar/?status=bosh` | Ro'yxat (status bo'yicha filtr) |
| GET | `/mashinalar/{id}` | Bittasini olish |
| PATCH | `/mashinalar/{id}` | Yangilash |
| DELETE | `/mashinalar/{id}` | O'chirish |

### Takliflar va monitoring

| Method | URL | Tavsif |
|---|---|---|
| GET | `/takliflar/?zapros_id=1` | Agent takliflari ro'yxati |
| GET | `/monitoring/summary` | Umumiy statistika |
| GET | `/monitoring/latency` | Agent javob berish vaqti |
| GET | `/monitoring/top-mashinalar` | Eng ko'p tavsiya qilingan mashinalar |

## Sozlamalar (.env)

| O'zgaruvchi | Default | Tavsif |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./freight.db` | Baza URL (PostgreSQL'ga o'tish uchun shuni o'zgartiring) |
| `OPENAI_API_KEY` | (bo'sh) | LLM normalizatsiya uchun. Bo'sh bo'lsa faqat lug'at ishlatiladi. |
| `GENERATOR_MIN_INTERVAL_SECONDS` | 60 | Eng kam interval (zaproslar orasidagi) |
| `GENERATOR_MAX_INTERVAL_SECONDS` | 600 | Eng ko'p interval |
| `GENERATOR_ENABLED` | true | Avto-generatorni yoqish/o'chirish |
| `AGENT_TOP_N` | 5 | Har zapros uchun nechta mashina tavsiya qilinadi |
| `AGENT_MAX_RADIUS_KM` | 500 | Maksimal qidiruv radiusi |

## Kuniga 400+ zapros olish uchun

`.env` da quyidagini sozlang:

```
GENERATOR_MIN_INTERVAL_SECONDS=60
GENERATOR_MAX_INTERVAL_SECONDS=180
```

Bu o'rtacha har 2 daqiqada zapros beradi: 24 * 60 / 2 = **720 ta/kun**.

400 ta uchun esa min=120, max=360 ishlatish mumkin (~480 ta/kun).

## PostgreSQL'ga o'tish

1. `.env` da `DATABASE_URL` ni o'zgartiring:
   ```
   DATABASE_URL=postgresql://user:pass@localhost:5432/freight
   ```
2. `pip install psycopg2-binary`
3. `alembic upgrade head` qayta ishga tushiring.

Kod o'zgarmaydi — SQLAlchemy ikkalasini ham bir xil tarzda ishlatadi.

## Texnologiyalar

- **Python 3.11+**
- **FastAPI** — REST API
- **SQLAlchemy 2.0** + **Alembic** — ORM va migration
- **LangGraph** — AI agent orkestratsiyasi
- **OpenAI GPT-4o-mini** — lokatsiya normalizatsiyasi (opsional)
- **APScheduler** — fon vazifalar
- **Pydantic v2** — validation
- **Pytest** — testlar

## Keyingi qadamlar (kelajak)

- [ ] PostGIS bilan geo-query optimallashtirish (katta hajmda)
- [ ] Mashina statusini avtomatik yangilash (band bo'lganda)
- [ ] Frontend dashboard (React + Recharts)
- [ ] Real haydovchi bilan SMS/Telegram integratsiya
- [ ] Yo'l holati va ob-havoga qarab dinamik reyting
- [ ] Mahalliy LLM (Ollama) bilan API xarajatini nolga tushirish
