# FinSight — AI-Powered Microfinance Analytics Platform

FinSight is an end-to-end analytics and operations intelligence platform built for microfinance institutions (MFIs) operating across India. It consolidates live portfolio data, machine learning forecasts, rule-based risk intelligence, and field operations planning into a single dashboard — giving field managers and zonal heads actionable insight instead of raw numbers.

---

## What It Does

| Module | Description |
|---|---|
| **Portfolio Dashboard** | Live KPIs — total disbursements, collections, collection rate, active loans, new customer acquisition |
| **Delinquency Analytics** | DPD-bucketed PAR analysis (Current / 1–30 / 31–60 / 60+ days), scaled from raw overdue data |
| **ML Forecasting** | Facebook Prophet models for loan disbursement, collections, and customer growth — with confidence intervals |
| **AI Advisor (XAI)** | Forward-chaining inference engine that fires alerts against live portfolio facts, with full rule transparency |
| **Branch Comparison** | Side-by-side multi-branch performance benchmarking across portfolio, loans, and collections |
| **Regional Map** | India choropleth — state-level performance visualization, colored by average collection efficiency |
| **Field Route Optimizer** | Greedy nearest-neighbor TSP solver integrated with Google Maps Distance Matrix for daily visit planning |
| **Client Analytics** | Demographic breakdowns — delinquency by age/gender, loan purpose distribution, client tenure cohorts |

---

## Analytics Architecture

```
┌─────────────────────────────────────────────────────┐
│                   React Frontend                    │
│  Dashboard · Forecast · Advisor · TSP · Regions     │
└──────────────────────┬──────────────────────────────┘
                       │ REST / JSON
┌──────────────────────▼──────────────────────────────┐
│               FastAPI Backend (port 8080)            │
│                                                     │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────┐  │
│  │  KPI Engine │  │  ML Forecast │  │ AI Advisor │  │
│  │  (SQL agg.) │  │  (Prophet)   │  │ (Rules XAI)│  │
│  └──────┬──────┘  └──────┬───────┘  └─────┬──────┘  │
│         │                │                │          │
│  ┌──────▼────────────────▼────────────────▼──────┐   │
│  │               MySQL · FinSight DB              │   │
│  │  client · loan · loan_repayment · arrears      │   │
│  │  office · group_ · org                         │   │
│  └────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

---

## ML Forecasting Models

Three pre-trained [Facebook Prophet](https://facebook.github.io/prophet/) models using **logistic growth** with seasonality detection and changepoint analysis.

| Model | Target Metric | Frequency | Horizon | Growth Cap |
|---|---|---|---|---|
| `disbursement_forecast_model.pkl` | Weekly loan disbursement (₹) | Weekly | 12 weeks | ₹13,05,000 |
| `collections_forecast_model.pkl` | Weekly principal collected (₹) | Weekly | 12 weeks | ₹1,30,000 |
| `growth_forecast_model.pkl` | Cumulative client count | Daily | 90 days | 250.5 |

**Reported accuracy:** 92.5% on validation set (MAPE 7.5%)

Each forecast returns historical actuals + predicted values + `yhat_lower` / `yhat_upper` confidence bands.

---

## AI Advisor — Explainable Rules Engine

The advisor uses a **forward-chaining inference engine** against a JSON knowledge base (`ai_modules/rules.json`). Every triggered alert includes a `reason` field naming the rule that fired — no black box.

**Live facts gathered from the database:**

| Fact | Source |
|---|---|
| `branch_collection_rate_30d` | 30-day rolling collection efficiency |
| `customer_growth_30d` | New client count vs prior month |
| `current_par_percent` | Overdue >30d / Total disbursed |

**Knowledge base — 8 rules:**

| Rule | Trigger | Alert |
|---|---|---|
| High Risk Branch | Collections forecast < ₹1L AND PAR > 10% | Critical Branch Warning |
| Slowing Growth | Forecasted growth < 10 clients | Stagnant Growth Detected |
| High Risk Loan (ML) | Risk score > 0.8 AND product = New Business Loan | Flag for Manual Review |
| Simple PAR Warning | PAR > 15% | High Portfolio at Risk |
| Pre-Delinquency | DPD between 25–30 days | Client Pre-Delinquent Warning |
| CIBIL Risk | CIBIL score < 600 | High-Risk Application |
| Collection Rate Warning | 30d collection rate < 85% | Poor Branch Performance |
| Stagnant Growth (Actual) | < 5 new clients in 30 days | Stagnant Growth |

---

## Field Route Optimizer

Solves a daily **Travelling Salesman Problem** for field agents:

1. Fetches real client IDs from the DB for the selected branch
2. Builds a full distance matrix via **Google Maps Distance Matrix API** (batched in chunks of 25, with exponential backoff retry)
3. Falls back to **Haversine × 1.4 tortuosity factor** if Google API is unavailable
4. Runs **greedy nearest-neighbor traversal** from branch → clients → branch
5. Optionally fetches a road-accurate polyline from Google Directions API
6. Returns total distance (km) and estimated fuel cost (distance × ₹5.5)

---

## Tech Stack

### Backend
- **FastAPI** (Python) — REST API, port 8080
- **MySQL** — primary data store
- **Facebook Prophet** — time-series forecasting
- **python-jose** — JWT authentication (12-hour tokens, role-scoped)
- **Google Maps APIs** — Distance Matrix + Directions

### Frontend
- **React 19** + **Vite 7**
- **Recharts** — line, area, bar, pie/donut charts
- **D3.js v7** + **@visx/geo** + **topojson-client** — India choropleth map
- **@react-google-maps/api** — interactive map for route visualization
- **Tailwind CSS** — styling
- **React Router DOM 7** — client-side routing

---

## Data Schema

Core tables in the `FinSight` MySQL database:

| Table | Key Columns |
|---|---|
| `client` | `id`, `account_no`, `display_name`, `office_id`, `submittedon_date` |
| `loan` | `id`, `client_id`, `principal_disbursed_derived`, `principal_outstanding_derived`, `approvedon_date` |
| `loan_repayment` | `loan_id`, `principal_amount`, `principal_completed_derived`, `duedate`, `dpd` |
| `arrears` | `loan_id`, `total_overdue_derived`, `dpd_days`, `overdue_since_date_derived` |
| `office` | `id`, `name` (format: `"087:Deogarh"`), `hierarchy` |
| `org` | `zone`, `branch`, `zonal_head`, `actual_state` — also drives login |

---

## API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/login` | None | Returns JWT for role-scoped access |
| `GET` | `/api/kpis` | Bearer | Portfolio KPIs — disbursed, collected, rate, loans, growth |
| `GET` | `/api/delinquency` | Bearer | DPD bucket breakdown (Current / 1–30 / 31–60 / 60+) |
| `GET` | `/api/branches` | None | List all branches from org table |
| `GET` | `/api/forecast/disbursement` | None | Prophet disbursement forecast |
| `GET` | `/api/forecast/collections` | None | Prophet collections forecast |
| `GET` | `/api/forecast/growth` | None | Prophet customer growth forecast |
| `GET` | `/api/advisor` | None | XAI advisor — live facts → rule inference → recommendations |
| `GET` | `/api/planning/route` | None | TSP route optimization for a branch |

Swagger docs available at `http://localhost:8080/docs`

---

## Roles & Access Control

| Role | Access |
|---|---|
| `admin` | All branches; branch filter via `?branch=` query param |
| `zonal_head` | Scoped to their assigned branch; enforced server-side |

Login: username = `Zonal_Head` value from `org` table, password = branch suffix (e.g. `Deogarh`)  
Admin override: `admin` / `admin123`

---

## Running Locally

### Prerequisites
- Python 3.9+
- Node.js 18+
- MySQL 8.0 (database `FinSight` populated via `backend/services/upload_csv.py`)

### Backend

```bash
cd backend

pip install fastapi uvicorn mysql-connector-python python-jose[cryptography] prophet pandas requests polyline

uvicorn main:app --reload --port 8080
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend: `http://localhost:5173`  
The Vite dev proxy forwards all `/api/*` requests to `http://localhost:8080` automatically.

---

## Project Structure

```
FinSight/
├── backend/
│   ├── main.py                          # FastAPI entry point
│   ├── api/
│   │   ├── routes.py                    # All API route handlers
│   │   └── auth.py                      # JWT auth dependency
│   ├── ai_modules/
│   │   ├── advisor_engine.py            # Forward-chaining inference engine
│   │   ├── route_optimizer.py           # Greedy TSP + Google Maps
│   │   └── rules.json                   # 8-rule knowledge base
│   ├── models/
│   │   ├── disbursement_forecast_model.pkl
│   │   ├── collections_forecast_model.pkl
│   │   └── growth_forecast_model.pkl
│   ├── services/
│   │   └── upload_csv.py                # One-time ETL loader
│   └── data/                            # Source CSVs for ETL
│
└── frontend/
    └── src/
        ├── App.jsx                      # Route definitions
        ├── components/ui/
        │   ├── SideBar.jsx
        │   └── GoogleMapView.jsx
        └── pages/
            ├── Dashboard.jsx
            ├── Forecast.jsx
            ├── AdvisorInsights.jsx
            ├── TSP.jsx
            ├── Branches.jsx
            ├── Regions.jsx
            ├── Client.jsx
            └── chatbot.jsx
```

---

## Notes

- MySQL credentials and API keys are currently hardcoded in `backend/api/routes.py` — move to a `.env` file before any deployment
- The Prophet models are global (not per-branch); branch filtering is logged but not applied at the model level
- Client GPS coordinates for route optimization are currently mocked around a central point (Ranchi area) — real coordinates would require a GPS field in the `client` table
- CORS is set to `*` for development; restrict to specific origins in production
