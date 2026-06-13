# Frontend — Freight Matching Dashboard

React + TypeScript + Ant Design dashboard for the freight matching AI agent backend.

## Stack

- **React 18** + **TypeScript**
- **Vite** — build tool
- **Ant Design 5** — UI library
- **react-router-dom** — routing
- **axios** — HTTP client
- **recharts** — charts
- **react-leaflet** — map (OpenStreetMap)
- **dayjs** — date formatting

## Strukturasi

```
frontend/
├── src/
│   ├── api/
│   │   ├── client.ts        # axios instance
│   │   └── endpoints.ts     # API funksiyalar
│   ├── components/
│   │   ├── AppLayout.tsx    # sidebar + header
│   │   ├── StatsCards.tsx   # summary kartochkalar
│   │   ├── LatencyCard.tsx  # min/avg/max latency
│   │   ├── TopMashinalarChart.tsx  # bar chart
│   │   └── UzbekistanMap.tsx       # Leaflet xarita
│   ├── pages/
│   │   ├── DashboardPage.tsx       # asosiy sahifa
│   │   ├── ZaproslarPage.tsx       # CRUD + takliflar
│   │   ├── MashinalarPage.tsx      # CRUD
│   │   └── TakliflarPage.tsx       # takliflar log
│   ├── types/index.ts       # TypeScript interfeyslar
│   ├── App.tsx
│   ├── main.tsx
│   └── index.css
├── index.html
├── package.json
├── tsconfig.json
└── vite.config.ts
```

## Ishga tushirish

### 1. Backend ishlab tursin

Avval boshqa terminalda backend ishga tushirilgan bo'lishi kerak:

```bash
cd ..        # loyiha root'ga qaytamiz
source venv/bin/activate
uvicorn app.main:app --reload
```

Backend `http://localhost:8000` da ishlaydi.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Brauzerda oching: **http://localhost:5173**

Vite proxy `/api` so'rovlarini avtomatik `http://localhost:8000`'ga yo'naltiradi.

## Sahifalar

| Yo'l | Sahifa | Tavsif |
|---|---|---|
| `/` | Dashboard | Summary, latency, top mashinalar, Uzbekiston xaritasi |
| `/zaproslar` | Zaproslar | CRUD + har bir zaprosning agent takliflari (Drawer) |
| `/mashinalar` | Mashinalar | CRUD + status filter |
| `/takliflar` | Takliflar | Barcha agent takliflari, zapros/mashina bo'yicha filtr |

## Auto-refresh

Dashboard sahifasida har **10 soniyada** ma'lumotlar yangilanadi (yoqib-o'chirish tugmasi bor). Avto-generator backend'da yoqilgan bo'lsa, real-time'da yangi zaproslarni ko'rib turasiz.

## Build (production)

```bash
npm run build
```

Natija `dist/` papkasida.
