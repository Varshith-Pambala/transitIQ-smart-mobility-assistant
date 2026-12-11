# TransitIQ – Smart Mobility & Journey Assistant

## 1. Project Overview
**TransitIQ** is a full-stack multi-transport journey planning, bike fuel calculation, and daily travel expense management web application built primarily for commuters in **Hyderabad & Telangana**, with extended city coverage across **Andhra Pradesh**.

## 2. Problem Statement
Daily commuters across Hyderabad and neighboring Telangana/AP cities frequently juggle between **Hyderabad Metro Rail**, **TSRTC/APSRTC public buses**, and **personal two-wheelers (bikes)** without an integrated tool to compare route distance, duration, transfers, real fuel cost, and monthly travel budget impact in their regional language.

## 3. Project Objectives
- Compare Metro, RTC Bus, Combined Metro+Bus, and Personal Bike routes side-by-side.
- Calculate personal bike fuel consumption and petrol expenses using real road distance (OSRM) and user-editable mileage.
- Provide personal daily & monthly travel budget tracking with Chart.js visualizations and threshold alerts.
- Support English, Telugu (`తెలుగు`), and Hindi (`हिन्दी`) with user-persisted language preferences.
- Clearly distinguish curated dataset estimates and manual user inputs from live road routing.

## 4. Key Features
- **Multi-Transport Journey Planner & Comparison**: Sort options by fastest, cheapest, shortest distance, or fewest transfers with interactive Leaflet maps.
- **Dedicated Bike Journey & Petrol Expense Planner**: Searchable bike model catalog (9 popular Indian commuter bikes + custom bikes), editable mileage (`40 km/L` editable baseline), one-way & round-trip calculations, and OSRM road routing with explicit fallback warnings.
- **Petrol Price Directory**: Telangana & Andhra Pradesh reference rates plus manual rate entry stored with date and source labels.
- **Daily & Monthly Budget Manager**: Set limits, record metro/bus/bike expenses, track utilization warnings, and inspect Chart.js mode breakdown & 14-day spend trends.
- **Travel History & Favourite Routes**: Save, filter, re-plan, and manage personal routes.
- **Regional Language Assistant**: Seamless switching between English, Telugu, and Hindi via `i18next`.
- **JWT Authentication**: Secure password hashing (`bcrypt`), JWT bearer tokens, and strict user-scoped data isolation.

## 5. Bike Mileage & Petrol Calculation Formulas
- **Fuel Required (Litres)** = `Distance (km) / Mileage (km/litre)`
- **Petrol Expense (₹)** = `Fuel Required (Litres) × Petrol Price (₹/litre)`
- **Round-Trip Distance (km)** = `One-Way Distance (km) × 2`

**Illustrative Example** (`20 km`, `40 km/L` editable baseline, `₹110/L`):
- Fuel consumption = `20 / 40 = 0.50 litres`
- Estimated petrol expense = `0.50 × 110 = ₹55.00`
- Round-trip = `40 km`, `1.00 litre`, `₹110.00`

## 6. Technology Stack
- **Frontend**: React 18, Vite, Tailwind CSS, React Router, Axios, React Leaflet, Leaflet, Chart.js, react-chartjs-2, i18next, react-i18next, Lucide React
- **Backend**: Python 3, FastAPI, Uvicorn, SQLAlchemy, SQLite, Pydantic v2, PyJWT, bcrypt, httpx
- **Maps & Routing**: OpenStreetMap tiles + OSRM driving route API
- **Testing**: Pytest + FastAPI TestClient

## 7. System Architecture
```
[React + Vite SPA]  --Axios (JWT Bearer + VITE_API_BASE_URL)-->  [FastAPI REST API]
        |                                                               |
  [Leaflet + OSM]                                              [SQLAlchemy + SQLite]
        |                                                               |
  [Chart.js + i18next]                                          [OSRM Road Routing]
```

## 8. Folder Structure
```text
transitiq-smart-mobility-assistant/
├── backend/
│   ├── app/
│   │   ├── api/            # Auth, locations, transport, journeys, bike/petrol, budget, history, preferences
│   │   ├── core/           # Settings & bcrypt/JWT security helpers
│   │   ├── database/       # SQLAlchemy session & idempotent Telangana/AP seed data
│   │   ├── models/         # 12 SQLite ORM tables
│   │   ├── schemas/        # Pydantic v2 validation & response schemas
│   │   ├── services/       # Bike fuel & Metro/Bus/Combined/Bike route services
│   │   ├── utils/          # Haversine & OSRM road routing helper
│   │   └── main.py         # FastAPI entry point & Swagger (/docs)
│   ├── tests/              # Automated backend test suite (pytest)
│   ├── requirements.txt
│   ├── .env.example
│   └── run.py
├── frontend/
│   ├── src/
│   │   ├── components/     # Navbar, Footer, RouteMap, LocationAutocomplete, ProtectedRoute
│   │   ├── context/        # AuthContext (JWT + language sync)
│   │   ├── i18n/           # en.json, te.json, hi.json
│   │   ├── layouts/        # MainLayout
│   │   ├── pages/          # Landing, Auth, Dashboard, Planner, Bike, Petrol, Budget, History, Favourites, Profile
│   │   ├── services/       # Centralized Axios API client
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── .env.example
│   ├── package.json
│   ├── tailwind.config.js
│   ├── vercel.json
│   └── vite.config.js
├── docs/
│   └── DEPLOYMENT.md
├── render.yaml
├── .gitignore
├── LICENSE
└── README.md
```

## 9. Database Design (SQLite)
12 relational tables initialized and seeded automatically on backend startup:
`users`, `locations`, `metro_stations`, `bus_stops`, `transport_routes`, `bike_models`, `petrol_prices`, `budgets`, `expenses`, `journey_history`, `favourites`, `user_preferences`.

## 10. Core REST API Endpoints
- **Auth**: `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`, `PUT /api/auth/me`
- **Locations**: `GET /api/locations`, `GET /api/locations/search`
- **Transport**: `GET /api/transport/metro`, `GET /api/transport/bus`, `GET /api/transport/bikes`
- **Journeys**: `POST /api/journeys/search`, `GET /api/journeys/{journey_id}`
- **Bike & Petrol**: `GET /api/bike/models`, `POST /api/bike/models`, `POST /api/bike/calculate`, `GET /api/petrol/prices`, `POST /api/petrol/prices`
- **Budget & Expenses**: `GET /api/budget`, `POST /api/budget`, `GET /api/budget/summary`, `POST /api/expenses`, `GET /api/expenses`, `DELETE /api/expenses/{expense_id}`
- **History & Favourites**: `GET /api/history`, `DELETE /api/history/{journey_id}`, `GET /api/favourites`, `POST /api/favourites`, `DELETE /api/favourites/{favourite_id}`
- **Preferences**: `GET /api/preferences/language`, `PUT /api/preferences/language`, `GET /api/preferences`, `PUT /api/preferences`

Interactive Swagger documentation is available at `/docs`.

## 11. Local Development Instructions

### Backend Setup
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python run.py
```
Backend runs at `http://localhost:8000` (Swagger docs at `http://localhost:8000/docs`).

### Run Backend Tests
```bash
cd backend
pytest -v
```

### Frontend Setup
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
Frontend runs at `http://localhost:5173`.

## 12. Environment Variables
- **Backend (`backend/.env`)**: `ENVIRONMENT`, `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `DATABASE_URL`, `CORS_ORIGINS`, `OSRM_BASE_URL`, `OSRM_TIMEOUT_SECONDS`
- **Frontend (`frontend/.env`)**: `VITE_API_BASE_URL`

## 13. Deployment (Render + Vercel)
See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for complete Render backend (including SQLite persistent disk configuration) and Vercel frontend instructions.

## 14. Screenshots
- `[Placeholder: Landing Page & Quick Route Search]`
- `[Placeholder: Multi-Transport Route Comparison + Leaflet Map]`
- `[Placeholder: Bike Journey & Petrol Expense Calculator]`
- `[Placeholder: Daily Travel Budget Manager & Chart.js Analytics]`

## 15. Transparency & Estimates Notice
- Metro & TSRTC/APSRTC routes, fares, and durations come from curated reference datasets (not live GPS arrival feeds).
- Petrol prices are illustrative reference seeds or user-entered manual prices (no fabricated live fuel API).
- Road distances use OSRM routing with an explicitly labeled fallback estimate if OSRM is unreachable.

## 16. Future Improvements
- Integration with verified real-time GTFS/transit feeds when publicly available.
- Verified regional fuel price API adapter.
- Export monthly travel expense reports as CSV/PDF.

## 17. License
MIT License — see [LICENSE](LICENSE).
