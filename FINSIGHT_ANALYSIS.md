# FinSight — Complete Project Analysis

> **Purpose:** This document is a full reference for the FinSight codebase — stack, architecture, every API endpoint, every page, every AI module, and known issues.

---

## Table of Contents

1. [What It Is](#1-what-it-is)
2. [Tech Stack](#2-tech-stack)
3. [Project Structure](#3-project-structure)
4. [Database Schema](#4-database-schema)
5. [Authentication & Authorization](#5-authentication--authorization)
6. [All API Endpoints](#6-all-api-endpoints)
7. [All Frontend Pages](#7-all-frontend-pages)
8. [AI / ML Modules](#8-ai--ml-modules)
9. [Data Ingestion](#9-data-ingestion)
10. [Known Gaps & Issues](#10-known-gaps--issues)
11. [How to Run](#11-how-to-run)

---

## 1. What It Is

FinSight is an **AI-powered microfinance management platform** built for field operations managers and zonal heads in India.

It consolidates loan portfolio monitoring, predictive ML forecasting, AI-driven risk alerts, field route optimization, branch performance comparison, and client analytics into one unified dashboard.

**Target users:**
- **Admin** — full visibility across all branches and regions
- **Zonal Head** — scoped view locked to their assigned branch

**Domain:** Microfinance / MFI operations in India (branch names follow format `087:Deogarh`)

---

## 2. Tech Stack

### Backend

| Layer | Technology | Notes |
|---|---|---|
| Framework | **FastAPI** (Python) | Entry point: `backend/main.py` |
| Server | **Uvicorn** | Port 8080 |
| Database | **MySQL** | Local instance, DB name: `FinSight` |
| Auth | **python-jose** (JWT) + OAuth2PasswordBearer | 12-hour token expiry |
| ML Forecasting | **Facebook Prophet** | 3 pre-trained `.pkl` models |
| AI Advisor | Custom **forward-chaining inference engine** | JSON knowledge base |
| Route Optimizer | **Google Maps Distance Matrix API** + Greedy Nearest Neighbor | Haversine fallback |
| Data Ingestion | **pandas** + **mysql-connector-python** | One-time ETL script |
| CORS | All origins `*` | Development config only |

### Frontend

| Layer | Technology | Version |
|---|---|---|
| Framework | **React** | 19.1.0 |
| Build Tool | **Vite** | 7.0.0 |
| Routing | **React Router DOM** | 7.6.3 |
| Styling | **Tailwind CSS** | 3.4.14 |
| Charts | **Recharts** | 3.0.0 |
| Maps | **@react-google-maps/api**, **react-leaflet**, **react-simple-maps** | — |
| Geo / Topo | **D3.js** v7, **@visx/geo**, **topojson-client** | India choropleth map |
| HTTP Client | **Axios** | 1.10.0 |
| Auth Decode | **jwt-decode** | 4.0.0 |
| Icons | **Lucide React** | 0.525.0 |
| Utilities | **lodash** | 4.17.21 |

### Dev Config

- Vite dev proxy: all `/api` requests → `http://localhost:8080`
- Path aliases: `@` → `src/`, `@components` → `src/components`, `@pages` → `src/pages`
- PostCSS + Autoprefixer for Tailwind processing
- ESLint with react-hooks and react-refresh plugins

---

## 3. Project Structure

```
FinSight-main/
├── backend/
│   ├── main.py                          # FastAPI app entry point, CORS, router mount
│   ├── api/
│   │   ├── routes.py                    # All API route handlers
│   │   └── auth.py                      # JWT decode + get_current_user dependency
│   ├── ai_modules/
│   │   ├── advisor_engine.py            # Forward-chaining inference engine
│   │   ├── route_optimizer.py           # Greedy TSP + Google Maps integration
│   │   ├── rules.json                   # Knowledge base (8 rules)
│   │   └── __init__.py
│   ├── models/
│   │   ├── disbursement_forecast_model.pkl
│   │   ├── collections_forecast_model.pkl
│   │   └── growth_forecast_model.pkl
│   ├── services/
│   │   └── upload_csv.py                # One-time ETL data loader
│   └── data/
│       └── schema_notes.md              # (empty placeholder)
│
└── frontend/
    ├── index.html
    ├── vite.config.js
    ├── tailwind.config.js
    ├── postcss.config.cjs
    ├── package.json
    └── src/
        ├── main.jsx                     # React DOM root, BrowserRouter
        ├── App.jsx                      # Route definitions
        ├── components/
        │   └── ui/
        │       ├── SideBar.jsx          # Collapsible nav sidebar
        │       └── GoogleMapView.jsx    # Google Maps renderer for TSP
        └── pages/
            ├── Login.jsx
            ├── Dashboard.jsx
            ├── Client.jsx
            ├── Branches.jsx
            ├── Regions.jsx
            ├── Forecast.jsx
            ├── chatbot.jsx
            ├── TSP.jsx
            └── AdvisorInsights.jsx
```

---

## 4. Database Schema

Reverse-engineered from SQL queries in `routes.py` and column definitions in `upload_csv.py`.

### Table: `client`
| Column | Type | Notes |
|---|---|---|
| id | INT PK | |
| account_no | VARCHAR | |
| display_name | VARCHAR | |
| date_of_birth | DATE | |
| office_id | INT FK → office.id | |
| staff_id | INT | |
| submittedon_date | DATE | |
| activatedon_userid | INT | |
| closedon_userid | INT | |
| client_classification_cv_id | INT | |
| reactivated_on_date | DATE | |
| reactivated_on_userid | INT | |

### Table: `loan`
| Column | Type | Notes |
|---|---|---|
| id | INT PK | |
| account_no | VARCHAR | |
| client_id | INT FK → client.id | |
| group_id | INT FK → group_.id | |
| product_id | INT | |
| loan_officer_id | INT | |
| principal_amount_proposed | DECIMAL | |
| approved_principal | DECIMAL | |
| principal_disbursed_derived | DECIMAL | |
| principal_outstanding_derived | DECIMAL | |
| annual_nominal_interest_rate | DECIMAL | |
| number_of_repayments | INT | |
| submittedon_date | DATE | |
| approvedon_date | DATE | Used for new customer counts |
| calculated_maturedon_date | DATE | |
| total_expected_repayment_derived | DECIMAL | |
| total_outstanding_derived | DECIMAL | |

### Table: `loan_repayment`
| Column | Type | Notes |
|---|---|---|
| id | INT PK | |
| loan_id | INT FK → loan.id | |
| fromdate | DATE | |
| duedate | DATE | Used for collection rate cutoffs |
| installment | INT | |
| principal_amount | DECIMAL | Expected principal |
| principal_completed_derived | DECIMAL | Collected principal |
| interest_amount | DECIMAL | |
| interest_completed_derived | DECIMAL | |
| completed_derived | BOOLEAN | |
| emi_cleared_on | DATE | |
| createdby_id | INT | |
| created_date | DATE | |
| lastmodifiedby_id | INT | |
| lastmodified_date | DATE | |

### Table: `arrears`
| Column | Type | Notes |
|---|---|---|
| loan_id | INT FK → loan.id | |
| principal_overdue_derived | DECIMAL | |
| interest_overdue_derived | DECIMAL | |
| fee_charges_overdue_derived | DECIMAL | |
| penalty_charges_overdue_derived | DECIMAL | |
| total_overdue_derived | DECIMAL | Used for PAR calculation |
| overdue_since_date_derived | DATE | |
| dpd_days | INT | Days past due — core delinquency metric |

### Table: `office`
| Column | Type | Notes |
|---|---|---|
| id | INT PK | |
| name | VARCHAR | Format: `"087:Deogarh"` — branch extracted via `SUBSTRING_INDEX(name, ':', -1)` |
| hierarchy | VARCHAR | |
| opening_date | DATE | |
| bm_staff_id | INT | |
| activation_date | DATE | |
| activatedby_userid | INT | |
| version | INT | |

### Table: `org`
| Column | Type | Notes |
|---|---|---|
| zone | VARCHAR | |
| branch | VARCHAR | Format: `"087:Deogarh"` |
| branch_name | VARCHAR | |
| zonal_head | VARCHAR | Used as login username |
| cm_id | INT | |
| circle_manager | VARCHAR | |
| actual_state | VARCHAR | |
| zh_id | INT | |

> **Login mechanism:** Username = `Zonal_Head`, Password = branch suffix (e.g. `Deogarh`). Admin override: `admin` / `admin123`.

### Table: `group_`
| Column | Notes |
|---|---|
| id, status_enum, activation_date, office_id, staff_id, display_name, hierarchy, closedon_date, account_no, version | Standard group entity |

---

## 5. Authentication & Authorization

### Flow

```
POST /api/login
  → Looks up org table: WHERE Zonal_Head = username AND branch_suffix = password
  → Returns JWT: { sub, role, branch, exp }
  → Frontend stores token in localStorage
  → All protected requests send: Authorization: Bearer <token>
```

### JWT Payload

```json
{
  "sub": "ZonalHeadName",
  "role": "admin" | "zonal_head",
  "branch": "Deogarh" | null,
  "exp": "<12 hours from login>"
}
```

### Role Behavior

| Role | Branch Filter | Search Bar |
|---|---|---|
| `admin` | Can query all branches, or filter via `?branch=` param | Enabled |
| `zonal_head` | Forced to their branch (server enforces this) | Disabled |

### Security Notes
- `SECRET_KEY = "your-secret-key"` — **hardcoded placeholder, not production-safe**
- MySQL password `BtKQ@448` hardcoded in `routes.py`
- Google Maps API key hardcoded in `routes.py`
- Several endpoints (`/api/advisor`, `/api/forecast/*`, `/api/planning/route`) have **no auth** — open routes

---

## 6. All API Endpoints

All routes are prefixed with `/api` and defined in `backend/api/routes.py`.

---

### `POST /api/login`

**Auth:** None  
**Body:** `application/x-www-form-urlencoded` — `username`, `password`

**Logic:**
1. Queries `org` table: `WHERE Zonal_Head = username AND SUBSTRING_INDEX(Branch, ':', -1) = password`
2. Falls back to hardcoded `admin` / `admin123`
3. Returns a signed JWT

**Response:**
```json
{
  "access_token": "<jwt>",
  "token_type": "bearer"
}
```

---

### `GET /api/branches`

**Auth:** None  
**Response:** Array of all branches from `org` table
```json
[
  { "branch": "087:Deogarh", "zonal_head": "RajeshKumar" },
  ...
]
```

---

### `GET /api/kpis`

**Auth:** Bearer JWT (required)  
**Query:** `?branch=Deogarh` (optional; ignored for non-admin users)

**SQL queries executed:**
1. `SUM(principal_amount)` → total disbursed
2. `SUM(principal_completed_derived)` → total collected
3. `COUNT(DISTINCT loan_id)` → active loans
4. Collection rate till June 30 of current year
5. New customers this month vs last month (first-time loan approvals)
6. Average loan per customer

**Response:**
```json
{
  "total_disbursed": 12500000.0,
  "total_collected": 11250000.0,
  "collection_rate": 90.0,
  "active_loans": 842,
  "average_loan_per_customer": 14810.42,
  "new_customers": 73,
  "new_customers_change_pct": 12.5,
  "branch_name": "Deogarh",
  "zonal_head": "RajeshKumar"
}
```

---

### `GET /api/delinquency`

**Auth:** Bearer JWT (required)  
**Logic:**
1. Gets `MAX(dpd_days)` and scales all values to a 0–90 range
2. Buckets clients: Current / 1–30 Days / 31–60 Days / 60+ Days
3. Returns percentage + count per bucket

**Response:**
```json
[
  { "name": "Current", "value": 85.2, "count": 3621, "color": "#059669" },
  { "name": "1-30 Days", "value": 8.1, "count": 344, "color": "#f59e0b" },
  { "name": "31-60 Days", "value": 4.3, "count": 183, "color": "#ef4444" },
  { "name": "60+ Days", "value": 2.4, "count": 102, "color": "#dc2626" }
]
```

---

### `GET /api/forecast/disbursement`

**Auth:** None  
**Query:** `?branch=<branch_name>` (required, but model is global — branch param is logged only)  
**Model:** `disbursement_forecast_model.pkl` — Prophet, weekly frequency, cap: 1,305,000

**Response:**
```json
{
  "branch": "Deogarh",
  "historical": [
    { "month": "Jan 2024", "actual": 245000.0, "predicted": null }
  ],
  "forecast": [
    {
      "month": "Aug 2025", "actual": null,
      "predicted": 312000.0,
      "confidence_low": 285000.0,
      "confidence_high": 339000.0
    }
  ]
}
```

---

### `GET /api/forecast/collections`

**Auth:** None  
**Query:** `?branch=<branch_name>`  
**Model:** `collections_forecast_model.pkl` — Prophet, weekly frequency, cap: 130,000

**Response:** Same structure as disbursement forecast.

---

### `GET /api/forecast/growth`

**Auth:** None  
**Query:** `?branch=<branch_name>`  
**Model:** `growth_forecast_model.pkl` — Prophet, **daily** frequency, 90-day horizon, cap: 250.5

**Response:** Same structure as disbursement forecast.

---

### `GET /api/advisor`

**Auth:** None  
**Query:** `?branch=<branch_name>` (optional)

**Live facts gathered from DB:**
| Fact | Query | Notes |
|---|---|---|
| `branch_collection_rate_30d` | `SUM(principal_completed) / SUM(principal_amount) * 100` last 30 days | |
| `customer_growth_30d` | COUNT new loans approved in last calendar month | |
| `current_par_percent` | `SUM(overdue > 30d) / SUM(principal_disbursed) * 100` | |

**Hardcoded demo facts (always injected):**
| Fact | Value |
|---|---|
| `forecasted_collections_next_week` | 85000 |
| `forecasted_growth_next_month` | 15 |
| `client_risk_score` | 0.85 |
| `loan_product_type` | "New Business Loan" |
| `client_current_dpd` | 28 |
| `applicant_cibil_score` | 550 |

**Response:**
```json
{
  "recommendations": [
    {
      "alert": "High Portfolio at Risk",
      "recommendation": "Branch PAR is over 15%. Investigate top delinquent clients.",
      "reason": "Simple PAR Warning"
    }
  ]
}
```

---

### `GET /api/planning/route`

**Auth:** None  
**Query:** `?branch=<branch_name>&num_clients=<int>` (default: 10)

**Logic:**
1. Fetches real `client.id` + `client.display_name` from DB for the branch (LIMIT num_clients)
2. Generates mock GPS coordinates around center point (lat: 23.1815, lon: 85.3055 — Ranchi area)
3. Calls Google Maps Distance Matrix API (batched in chunks of 25)
4. Runs greedy nearest-neighbor traversal
5. Optionally fetches Google Directions polyline for road-accurate path

**Response:**
```json
{
  "optimized_route": [
    { "step": 1, "id": "BRANCH", "name": "Branch Deogarh", "lat": 23.1815, "lon": 85.3055, "type": "branch", "distance_from_last": 0.0 },
    { "step": 2, "id": "1234", "name": "Client Name", "lat": 23.19, "lon": 85.31, "type": "client", "distance_from_last": 1.24 }
  ],
  "total_distance_km": 18.7,
  "client_count": 10,
  "estimated_fuel_cost": 103,
  "data_source": "Google Maps API",
  "polyline": [[23.18, 85.30], [23.19, 85.31]]
}
```

---

## 7. All Frontend Pages

### Sidebar Navigation

The `SideBar.jsx` component is shared across all pages. It auto-highlights the active route using `useLocation()`.

| Nav Item | Route | Icon |
|---|---|---|
| Dashboard | `/Dashboard` | Home |
| Clients | `/clients` | Users |
| Branches | `/branches` | Building2 |
| Regional Map | `/region` | CreditCard |
| Forecast | `/forecast` | BarChart3 |
| Chatbot | `/chatbot` | Bot |
| TSP | `/TSP` | Map |
| AdvisorInsights | `/AdvisorInsights` | BookAlert |
| Settings | `/settings` | Settings |

The sidebar supports a **collapse toggle** — when collapsed it shows only icons.

---

### Page: `/` — Login (`Login.jsx`)

**What it does:**
- Standard login form with username + password fields
- Password show/hide toggle
- Calls `POST /api/login` with `application/x-www-form-urlencoded`
- On success: stores JWT in `localStorage` as `"token"`, redirects to `/Dashboard`
- Client-side validation for empty fields

**UI details:**
- FinSight logo + branding
- Emerald green color scheme
- "Secure Access" badge with bank-level encryption messaging
- Decorative blurred circles in background

---

### Page: `/Dashboard` — Dashboard (`Dashboard.jsx`)

**What it does:**
- Main overview page — the first thing users see after login
- Decodes JWT from localStorage to determine role (admin vs zonal_head)
- Admin: search bar to filter any branch; Zonal Head: locked to their branch

**API calls:**
- `GET /api/kpis` — fetches KPI metrics, re-fetches on branch change
- `GET /api/delinquency` — fetches delinquency bucket data, re-fetches on branch change
- `GET /api/branches` — populates branch search dropdown
- `GET /api/advisor` — fetches AI alerts (with 1.5s delay after mount)

**Components rendered:**
- `SearchBar` — branch search with autocomplete dropdown (admin only)
- `MetricCard` (×4) — Total Portfolio, Active Loans, Collection Rate, New Customers
- `LoanDisbursementChart` — AreaChart of monthly disbursements (static sample data)
- `DelinquencyChart` — PieChart (donut) from live `/api/delinquency` data
- `AcceptanceChart` — Stacked BarChart of loan acceptance vs rejection (static sample data)
- `TopRightAlert` — animated sliding alert card (top-right corner)

**AI Alert system:**
- Fetches recommendations from `/api/advisor` after 1.5s delay
- Cycles through alerts every 10 seconds with slide-in/out CSS transition
- Color-coded by severity: red (Critical), amber (Warning), green (Opportunity), blue (default)
- Clicking the alert navigates to `/AdvisorInsights`

---

### Page: `/clients` — Client Analytics (`Client.jsx`)

**What it does:**
- Purely static analytics page — all data is hardcoded sample data, no API calls
- Provides demographic breakdowns of the client base

**Charts rendered:**
- `DelinquencyByAgeChart` — Grouped BarChart: total vs delinquent clients by age group (18–25, 26–35, 36–45, 46–55, 56–65, 65+)
- `ClientTimelineChart` — AreaChart: new client acquisitions per month (Jan 2023 – Jun 2024)
- `DelinquencyByGenderChart` — Stacked BarChart: current vs delinquent split for Male / Female
- `LoanPurposeChart` — PieChart: Small Business (34.2%), Agriculture (23.1%), Education (15.4%), Healthcare (9.7%), Home Improvement (9.3%), Emergency (8.3%)
- `ClientTenureChart` — Horizontal BarChart: clients by tenure bands (0-6 months to 5+ years)

**KPI Cards:**
- Total Clients: 4,256
- Delinquent Clients: 300 (7.1% rate)
- Average Tenure: 2.8 years
- Gender Split: 57% Male / 43% Female

**Key Insights section:** Three narrative cards (Growth Trend, Risk Factor, Business Focus)

---

### Page: `/Branches` — Branch Comparison (`Branches.jsx`)

**What it does:**
- Allows comparing up to 6 branches side-by-side
- All branch data is **procedurally generated** (250 fake branches) — not from the database

**Sample branches (first 20 hardcoded):**
- Mumbai Central, Delhi NCR, Bangalore Tech, Chennai Main, Hyderabad Central, Pune West, Kolkata East, Ahmedabad North, Jaipur Central, Lucknow Main, Kochi Marine, Indore Trade, Nagpur Orange, Bhopal Lake, Visakhapatnam Port, Surat Diamond, Kanpur Industrial, Coimbatore Textile, Vadodara Refinery, Agra Heritage

**Remaining 230:** Random branches across Bihar, Odisha, Jharkhand, Chhattisgarh, Assam, Punjab, etc. with random performance 70–100%.

**Comparison modes (selectable metric):** Portfolio | Loans | Collections

**Visualizations:**
- **Gauge charts** (SVG circles) per branch showing selected metric as percentage of max
- **Mini metrics grid** (Portfolio, Loans, Collections, Performance) per branch card
- **Multi-Metric Line Chart** — normalized 0-100 comparison across Portfolio / Loans / Collections / Performance
- **Head-to-Head horizontal bars** (only when exactly 2 branches selected)
- Performance badges: Excellent / Good / Average / Needs Attention

**Header KPIs:** Total Branches (237), Avg Performance, Top Performer, Total Portfolio

---

### Page: `/region` — Regional Map (`Regions.jsx`)

**What it does:**
- Renders a **custom India SVG choropleth map** — each state path is hardcoded SVG `<path>` data
- States are colored by average collection performance of branches within them
- Hovering a state shows a tooltip with branch count, portfolio, and avg performance

**Color scale:**
| Performance | Color |
|---|---|
| ≥ 90% | #059669 (emerald) |
| ≥ 85% | #10b981 |
| ≥ 80% | #34d399 |
| ≥ 75% | #fbbf24 (amber) |
| ≥ 70% | #f59e0b |
| < 70% | #ef4444 (red) |
| No data | #94a3b8 (grey) |

**Branch count data (hardcoded BRANCH_COUNTS object):**
- Rajasthan: 55, Bihar: 53, UP: 38, MP: 30, Haryana: 27, Punjab: 7, etc.

**Branch performance data:** 35 hardcoded office entries across states

**No API calls** — fully static/hardcoded data.

---

### Page: `/forecast` — ML Forecasting (`Forecast.jsx`)

**What it does:**
- Lets users select a forecast type, click "Run Forecast", and see ML predictions vs historical data
- Connects to live Prophet models via the backend API

**Forecast options:**
| ID | Title | API Endpoint | Unit | Notes |
|---|---|---|---|---|
| `disbursement` | Loan Disbursement | `/api/forecast/disbursement?branch=087:Deogarh` | ₹ | Live API |
| `collections` | Collection Rate | `/api/forecast/collections?branch=254:Mungra Badshahpur` | % | Live API |
| `customers` | Customer Growth | `/api/forecast/growth?branch=167:Gwalior` | count | Live API |
| `delinquency` | Delinquency Rate | None | % | Static fallback data |

> **Note:** Branch names are hardcoded in the `forecastOptions` array in the frontend. Not dynamic.

**Chart:** LineChart with two lines — "Historical Data" (solid green) and "ML Prediction" (dashed blue) + optional confidence interval lines (light cyan)

**After chart loads:**
- `ForecastExplanation` component renders an AI-generated narrative explaining the observed pattern for that forecast type (static text per forecast ID)
- "Model Information" section shows: Algorithm (Prophet), Training Data (8 months), Accuracy (92.5%, MAPE 7.5%)

**State management:** `selectedOption`, `isLoading`, `forecastResults` (the `{historical, forecast}` object)

---

### Page: `/chatbot` — AI Assistant (`chatbot.jsx`)

**What it does:**
- Chat UI with message bubbles, timestamps, typing indicator
- **No backend integration** — purely client-side keyword matching

**Bot response logic (`generateBotResponse`):**
```
"hello"    → intro message
"loans"    → loan management info
"customers"→ customer analytics info
"branches" → branch performance info
"reports"  → reports help
default    → generic fallback response
```

**UI:**
- Green bot avatar with MessageCircle icon
- User avatar with "U" initial
- Three animated pulsing dots as typing indicator
- Textarea input with Enter to send (Shift+Enter for new line)

**Known gap:** This is clearly a placeholder. No LLM, no RAG, no backend call.

---

### Page: `/TSP` — Field Operations Planner (`TSP.jsx`)

**What it does:**
- Route optimization tool for field agents visiting clients
- Calls `/api/planning/route` to get an optimized itinerary
- Renders the route on a Google Map

**Left panel:**
- Branch selector dropdown (3 hardcoded options: 087:Deogarh, 254:Mungra Badshahpur, 167:Gwalior)
- Daily Visit Target number input (default: 4, max: 50)
- "Optimize Route" button
- Route Summary cards (Total Distance, Stops, Est. Fuel Cost = distance × ₹5.5)
- Optimized Itinerary list — numbered stops with branch/client type icons and distance from previous

**Right panel:**
- `GoogleMapView` component renders the map with markers and route polyline
- Placeholder overlay shown when no route has been calculated yet

**API call:**
```
GET http://127.0.0.1:8080/api/planning/route?branch=Deogarh&num_clients=4
```
Note: This calls the backend directly (not via Vite proxy) using `127.0.0.1:8080`.

---

### Page: `/AdvisorInsights` — Advisor Insights (`AdvisorInsights.jsx`)

**What it does:**
- Displays AI-generated risk alerts and recommendations as cards
- Each card shows: alert type, affected branch, recommendation text, rule name (XAI)
- Clicking a card opens a detailed modal

**⚠️ Known issue:** Despite a live `/api/advisor` endpoint existing, this page uses **hardcoded `mockRecommendations`** — the API is never called.

**Mock data (4 hardcoded recommendations):**
1. **Critical Risk** — `087:Deogarh` — PAR exceeded threshold (Simple PAR Warning)
2. **Warning** — `254:Mungra Badshahpur` — Collection efficiency decline
3. **Opportunity** — `156:Hazaribagh Branch` — High performance signal, expansion candidate
4. **Warning** — `203:Giridih Office` — Portfolio concentration risk (68% agricultural)

**Card severity colors:**
- `critical` → red (bg-red-50, border-red-200, text-red-700)
- `warning` → yellow
- `opportunity` → green

**Detail Modal contains:**
- Overview (detailed explanation text)
- "How This Rule Works" (rule logic in monospace box)
- Key Metrics grid (PAR %, borrowers at risk, potential loss, etc.)
- Recommended Actions (numbered list)

**Loading state:** 1.5s simulated delay with pulsing `Zap` icon and "Running inference engine..." text

---

## 8. AI / ML Modules

### 8.1 Prophet Forecasting Models

Three pre-trained Prophet models stored as pickle files in `backend/models/`:

| Model File | Frequency | Horizon | Cap (logistic growth) |
|---|---|---|---|
| `disbursement_forecast_model.pkl` | Weekly | 12 weeks | 1,305,000 |
| `collections_forecast_model.pkl` | Weekly | 12 weeks | 130,000 |
| `growth_forecast_model.pkl` | Daily | 90 days | 250.5 |

All models use **logistic growth mode** (`floor=0`). This constrains forecasts to realistic bounds.

**Prophet features used:** Seasonality detection, trend changepoints, confidence interval (`yhat_lower`, `yhat_upper`)

**Training data:** 8 months of historical MFI data (original CSVs not in repo)

**Accuracy claim:** 92.5% on validation set, MAPE 7.5% (as displayed in the frontend)

**Loading:** Models are loaded at startup in `routes.py`. If loading fails, endpoints return HTTP 500.

---

### 8.2 Rules-Based Inference Engine (XAI Advisor)

**Files:**
- `backend/ai_modules/advisor_engine.py` — engine logic
- `backend/ai_modules/rules.json` — knowledge base

**Architecture:** Forward-chaining expert system
1. Facts are gathered (from DB + hardcoded values)
2. Every rule in `rules.json` is evaluated against the fact set
3. A rule "fires" if ALL its `if` conditions are satisfied
4. Fired rules return their `then` block + `reason` (rule name) for explainability

**Supported operators:**
- `greater_than` — numeric comparison
- `less_than` — numeric comparison
- `equals` — string equality

**The 8 rules in `rules.json`:**

| Rule Name | Trigger Condition | Alert |
|---|---|---|
| High Risk Branch (Low Collections) | `forecasted_collections_next_week < 100000` AND `current_par_percent > 10` | Critical Branch Warning! |
| Slowing Customer Growth (Forecast) | `forecasted_growth_next_month < 10` | Stagnant Growth Detected |
| High Risk New Loan (ML Score) | `client_risk_score > 0.8` AND `loan_product_type = "New Business Loan"` | High-Risk Application (ML) |
| Simple PAR Warning | `current_par_percent > 15` | High Portfolio at Risk |
| Client Approaching Delinquency | `client_current_dpd > 25` AND `client_current_dpd < 30` | Client Pre-Delinquent Warning |
| High-Risk Applicant (CIBIL) | `applicant_cibil_score < 600` | High-Risk Application (CIBIL) |
| Branch Collection Rate Warning | `branch_collection_rate_30d < 85` | Poor Branch Performance |
| Stagnant Customer Growth (Actual) | `customer_growth_30d < 5` | Stagnant Growth (Actual) |

**XAI (Explainable AI):** Each fired recommendation includes `"reason": "<rule_name>"` so users know exactly which rule triggered the alert.

---

### 8.3 TSP Route Optimizer

**File:** `backend/ai_modules/route_optimizer.py`

**Algorithm:** Greedy Nearest Neighbor (approximate TSP solver)

**Full pipeline:**

```
1. Receive branch location + list of clients with coordinates
2. Build distance matrix:
   a. Call Google Maps Distance Matrix API (batched, max 25 per request)
   b. Retry up to 3 times per batch with exponential backoff (0.5s, 1s, 2s)
   c. If Google API fails → fall back to Haversine × 1.4 (tortuosity factor)
3. Run greedy traversal:
   a. Start at branch
   b. Each step: visit the nearest unvisited client
   c. Return to branch at end
4. (Optional) Call Google Directions API for road-accurate polyline
5. Return full itinerary + total distance + estimated fuel cost (distance × ₹5.5)
```

**Key constants:**
| Constant | Value | Meaning |
|---|---|---|
| `GOOGLE_MATRIX_MAX` | 25 | Max origins per Distance Matrix request |
| `DEFAULT_TORTUOSITY` | 1.4 | Road distance ≈ straight-line × 1.4 |
| `REQUEST_TIMEOUT` | 10s | Per HTTP request timeout |
| `MAX_RETRIES` | 3 | Retries for Google API calls |

**`generate_mock_coordinates(center_lat, center_lon, num_points, radius_km=10)`**
- Uses polar coordinates with uniform random radius and angle
- Converts km offset to lat/lon delta using Earth geometry
- All client GPS coordinates in the system are currently mocked this way

**`haversine_distance(lat1, lon1, lat2, lon2)`**
- Standard great-circle distance formula
- Returns kilometers
- Used as fallback when Google API is unavailable

---

## 9. Data Ingestion

**File:** `backend/services/upload_csv.py`

This is a **one-time ETL script** — all task entries are commented out, meaning data has already been loaded.

**Purpose:** Loads CSV/Excel files from `backend/data/` into MySQL tables.

**Tables loaded (all tasks now commented out):**
| Source File | Target Table |
|---|---|
| `new_group.csv` | `group_` |
| `new_loan.csv` | `loan` |
| `new_client.csv` | `client` |
| `new_loan_repayment.csv` | `loan_repayment` |
| `new_ORG.xlsx` | `org` |
| `new_office.csv` | `office` |
| `cleaned_arrears.csv` | `arrears` |

**Data cleaning applied:**
- Strip whitespace from column names
- Replace NaN / NA / `"nan"` / empty string → Python `None` (MySQL NULL)
- Parse date columns via `pd.to_datetime(errors='coerce', dayfirst=True)` → `YYYY-MM-DD`
- Use `.item()` on numpy scalars for MySQL compatibility

**Date columns handled:**
`fromdate`, `duedate`, `created_date`, `lastmodified_date`, `emi_cleared_on`, `submittedon_date`, `approvedon_date`, `activation_date`, `closedon_date`, `calculated_maturedon_date`, `opening_date`, `overdue_since_date_derived`, `date_of_birth`, `office_joining_date`, `reactivated_on_date`

---

## 10. Known Gaps & Issues

| # | Issue | Location | Severity |
|---|---|---|---|
| 1 | **AdvisorInsights uses hardcoded mock data** — live `/api/advisor` endpoint exists but is never called | `AdvisorInsights.jsx` | Medium |
| 2 | **Chatbot is keyword-only** — no LLM, no RAG, no backend call | `chatbot.jsx` | Low (placeholder) |
| 3 | **Client GPS coordinates are always mocked** — `generate_mock_coordinates()` generates random points near Ranchi | `route_optimizer.py` | Medium |
| 4 | **Branch hardcoded in Forecast page** — `apiEndpoint` strings hardcode specific branch names instead of being dynamic | `Forecast.jsx` → `forecastOptions` | Medium |
| 5 | **MySQL credentials in source** — `password="BtKQ@448"` hardcoded in `routes.py` | `api/routes.py` | High |
| 6 | **JWT secret is placeholder** — `SECRET_KEY = "your-secret-key"` | `api/routes.py`, `api/auth.py` | High |
| 7 | **Google Maps API key in source** — hardcoded in `routes.py` | `api/routes.py` | High |
| 8 | **Branches page is fully synthetic** — 250 procedurally generated branches, not DB data | `Branches.jsx` | Medium |
| 9 | **Client page is fully static** — no API calls, all charts use hardcoded sample data | `Client.jsx` | Medium |
| 10 | **Regions map is fully static** — SVG path data and branch counts are hardcoded | `Regions.jsx` | Medium |
| 11 | **TSP page bypasses Vite proxy** — calls `http://127.0.0.1:8080` directly instead of `/api/planning/route` | `TSP.jsx` | Low |
| 12 | **CORS set to `*`** — must be restricted to specific origins for production | `main.py` | High (production) |
| 13 | **No refresh token logic** — JWT expires after 12 hours with no renewal flow | `auth.py` | Medium |
| 14 | **Prophet model is global** — all branches share one model; branch param is logged but not used for filtering | `routes.py` | Medium |

---

## 11. How to Run

### Prerequisites

- Python 3.9+
- Node.js 18+
- MySQL 8.0 running locally
- Database `FinSight` already populated (data was loaded via `upload_csv.py`)

### Backend

```bash
cd backend

# Install dependencies (requirements.txt not in repo — install manually)
pip install fastapi uvicorn mysql-connector-python python-jose[cryptography] prophet pandas requests polyline

# Start the server
uvicorn main:app --reload --port 8080
```

Server will be available at `http://localhost:8080`  
API docs (auto-generated Swagger): `http://localhost:8080/docs`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend will be available at `http://localhost:5173`  
The Vite dev proxy automatically forwards `/api/*` → `http://localhost:8080`

### Default Login Credentials

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Zonal Head | `<Zonal_Head value from org table>` | `<branch suffix from org table>` |

Example zonal head login: Username = `RajeshKumar`, Password = `Deogarh`  
(These values depend on what was loaded into the `org` table from `new_ORG.xlsx`)

### Environment Variables (currently hardcoded — should be moved to `.env`)

| Variable | Current Location | Value |
|---|---|---|
| MySQL password | `routes.py` | `BtKQ@448` |
| JWT secret | `routes.py`, `auth.py` | `your-secret-key` |
| Google Maps API key | `routes.py` | `AIzaSyDTlQ77x...` |
| Backend URL | `TSP.jsx` | `http://127.0.0.1:8080` |

---

## Appendix: Component Dependency Map

```
App.jsx
├── Login.jsx
│   └── (axios POST /api/login)
├── Dashboard.jsx
│   ├── SideBar.jsx
│   ├── SearchBar (inline) ← GET /api/branches
│   ├── MetricCard (inline) ← GET /api/kpis
│   ├── DelinquencyChart (inline) ← GET /api/delinquency
│   ├── LoanDisbursementChart (inline) [static data]
│   ├── AcceptanceChart (inline) [static data]
│   └── TopRightAlert (inline) ← GET /api/advisor
├── Client.jsx
│   ├── SideBar.jsx
│   └── [all charts use static data]
├── Branches.jsx
│   ├── SideBar.jsx
│   └── [all data procedurally generated]
├── Regions.jsx
│   ├── SideBar.jsx
│   └── IndiaMap (inline SVG) [static data]
├── Forecast.jsx
│   ├── SideBar.jsx
│   ├── ForecastConfig (inline)
│   ├── ForecastChart (inline) ← GET /api/forecast/*
│   └── ForecastExplanation (inline) [static text]
├── chatbot.jsx
│   ├── SideBar.jsx
│   └── [no API calls]
├── TSP.jsx
│   ├── SideBar.jsx
│   ├── GoogleMapView.jsx ← GET /api/planning/route
│   └── (direct fetch to http://127.0.0.1:8080)
└── AdvisorInsights.jsx
    ├── SideBar.jsx
    └── [hardcoded mockRecommendations — /api/advisor NOT called]
```

---

*Document generated from full codebase analysis of FinSight-main. Last updated: July 2026.*
