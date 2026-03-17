# 🧠 AI Sentiment Dashboard

Real-time sentiment analysis and trend detection dashboard for social media / comments.
Built with **Next.js 14**, **FastAPI**, and **OpenRouter** (LLM-powered analysis).

---

## 📁 Directory Structure

```
ai-sentiment-dashboard/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── main.py             # App entrypoint + CORS + routers
│   │   ├── core/
│   │   │   ├── config.py       # Pydantic settings (env vars)
│   │   │   └── database.py     # Async SQLAlchemy + SQLite
│   │   ├── models/
│   │   │   ├── comment.py      # Comment ORM model
│   │   │   └── trend.py        # Trend ORM model
│   │   ├── services/
│   │   │   ├── openrouter.py   # OpenRouter AI service
│   │   │   ├── sentiment.py    # Sentiment analysis + storage
│   │   │   ├── analytics.py    # Stats, timeseries, breakdown
│   │   │   └── trends.py       # AI trend summarization
│   │   ├── api/routes/
│   │   │   ├── sentiment.py    # POST /api/sentiment/analyze
│   │   │   ├── analytics.py    # GET  /api/analytics/*
│   │   │   ├── stream.py       # GET  /api/stream/live (SSE)
│   │   │   └── trends.py       # POST /api/trends/generate
│   │   └── utils/
│   │       └── schemas.py      # Pydantic request/response schemas
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/                   # Next.js 14 frontend
│   ├── app/
│   │   ├── page.tsx            # Main dashboard page
│   │   ├── layout.tsx          # Root layout
│   │   ├── globals.css         # Tailwind + custom styles
│   │   ├── types/index.ts      # TypeScript interfaces
│   │   ├── api/client.ts       # API fetch utilities
│   │   ├── hooks/
│   │   │   └── useLiveStream.ts # SSE hook for real-time data
│   │   ├── lib/utils.ts        # cn, formatScore, color helpers
│   │   └── components/
│   │       ├── ui/
│   │       │   ├── StatCard.tsx
│   │       │   └── LiveBadge.tsx
│   │       ├── charts/
│   │       │   ├── SentimentPieChart.tsx
│   │       │   ├── TimeSeriesChart.tsx
│   │       │   ├── SourceBarChart.tsx
│   │       │   └── EmotionRadarChart.tsx
│   │       └── dashboard/
│   │           ├── CommentAnalyzer.tsx
│   │           ├── CommentFeed.tsx
│   │           ├── TrendsPanel.tsx
│   │           └── BatchUploader.tsx
│   ├── next.config.js
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   └── package.json
│
└── README.md
```

---

## 🚀 Quick Start

### 1. Get an OpenRouter API Key
Sign up at [https://openrouter.ai](https://openrouter.ai) and copy your API key.
Free models are available (default: `meta-llama/llama-3.1-8b-instruct:free`).

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and set OPENROUTER_API_KEY=your_key_here

# Run the server
uvicorn app.main:app --reload --port 8000
```

Backend runs at: http://localhost:8000  
API docs at: http://localhost:8000/docs

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

Frontend runs at: http://localhost:3000

---

## 🔑 Environment Variables

### Backend (`backend/.env`)
```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_MODEL=meta-llama/llama-3.1-8b-instruct:free
DEBUG=false
DATABASE_URL=sqlite+aiosqlite:///./sentiment.db
ALLOWED_ORIGINS=["http://localhost:3000"]
```

### Other OpenRouter Models
| Model | ID |
|---|---|
| Llama 3.1 8B (free) | `meta-llama/llama-3.1-8b-instruct:free` |
| Llama 3.1 70B | `meta-llama/llama-3.1-70b-instruct` |
| GPT-4o Mini | `openai/gpt-4o-mini` |
| Claude 3 Haiku | `anthropic/claude-3-haiku` |

---

## 📡 REST API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/sentiment/analyze` | Analyze single comment |
| POST | `/api/sentiment/analyze/batch` | Analyze up to 100 comments |
| GET | `/api/sentiment/recent` | Get recent analyzed comments |
| GET | `/api/analytics/overview` | Sentiment stats overview |
| GET | `/api/analytics/timeseries` | Time-series sentiment data |
| GET | `/api/analytics/sources` | Breakdown by source platform |
| GET | `/api/analytics/emotions` | Emotion distribution |
| GET | `/api/analytics/topics` | Top topics by volume |
| GET | `/api/stream/live` | SSE real-time stream |
| POST | `/api/trends/generate` | AI-generated trend summary |
| GET | `/api/trends/` | List all trend summaries |

---

## ✨ Features

- **Single & Batch Analysis** — analyze 1 or up to 100 comments at once
- **Real-time SSE Stream** — dashboard auto-updates every 3 seconds
- **Emotion Detection** — joy, anger, sadness, fear, surprise, disgust
- **Source Tracking** — Twitter, Reddit, YouTube, News, Custom
- **AI Trend Summaries** — LLM-powered topic summaries with keywords
- **4 Interactive Charts** — Pie, Area, Bar, Radar (Recharts)
- **Tabbed UI** — Overview / Analyze / Trends
- **SQLite persistence** — all data saved locally, no external DB needed
