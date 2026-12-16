# TransitIQ – Smart Mobility & Journey Assistant

> **"One Platform. Smarter Journeys."**

## 1. Project Overview
**TransitIQ** is a full-stack multi-transport journey planning, global map search, bike fuel calculation, and daily travel expense management web application built with a primary focus on **Hyderabad & Telangana/Andhra Pradesh**, plus worldwide place search and road routing.

## 2. Key Features
- **Global Location Search & 3-Method Selection**:
  1. Debounced global place search powered by OpenStreetMap **Nominatim** (with **Photon** fallback and local Hyderabad/Telangana/AP transit hub enrichment).
  2. **Use My Current Location**: Permission-based browser GPS geolocation + reverse geocoding.
  3. **Select on Map**: Click anywhere on the interactive Leaflet map to pin and reverse-geocode start or destination locations, plus Clear and Swap controls.
- **Interactive OpenStreetMap & Traffic Visualization**:
  - Zoom, drag/pan, scale bar, fullscreen mode, auto-fit bounds, and route distance/duration badges.
  - Traffic overlay controls (`Show Traffic`, `Hide Traffic`, `Show Low-Traffic Roads`, `Show Heavy-Traffic Roads`) with Red/Orange/Green/Grey legend.
  - Optional live traffic via Mapbox (`MAPBOX_ACCESS_TOKEN`); when unconfigured, honestly displays Grey `Unavailable` status explaining OSRM does not include live traffic.
- **Complete Hyderabad Metro Rail Planner (`/metro`)**:
  - 57+ stations across Red, Blue, and Green Lines with interchanges at Ameerpet, Parade Ground / JBS, and MG Bus Station, fare-slab estimates, and reference operating hours.
- **TSRTC & RTC Bus Planner (`/bus`)**:
  - Curated TSRTC & APSRTC bus stop search, direct & 1-transfer corridors (`10K`, `218D`, `127K`, `113M`, `Pushpak`, etc.), stop markers, and route maps.
- **Personal Bike Journey & Petrol Expense Planner (`/bike-planner`)**:
  - Brand, model, fuel type, rider count (within legal 2-wheeler max of 2), editable mileage, OSRM alternative route comparison, one-way & round-trip math, and automatic city-based petrol defaults.
- **City-Based Petrol Prices (`/petrol-prices`)**:
  - Automatically resolves petrol rates by detected starting city with freshness/source labels and manual editing.
- **Daily & Monthly Budget Manager (`/budget`), History (`/history`), Favourites (`/favourites`), & Regional Languages (`en`, `te`, `hi`)**.

## 3. Bike Mileage & Petrol Calculation Formulas
- **Fuel Required (Litres)** = `Distance (km) / Mileage (km/litre)`
- **Petrol Expense (₹)** = `Fuel Required (Litres) × Petrol Price (₹/litre)`
- **Round-Trip Distance (km)** = `One-Way Distance (km) × 2`

## 4. Technology Stack
- **Frontend**: React 18, Vite, Tailwind CSS, React Router, Axios, React Leaflet, Leaflet, Chart.js, react-chartjs-2, i18next, react-i18next, Lucide React
- **Backend**: Python 3, FastAPI, Uvicorn, SQLAlchemy, SQLite, Pydantic v2, PyJWT, bcrypt, httpx
- **Geocoding & Routing**: OpenStreetMap Nominatim + Photon fallback, OSRM driving routes (with explicit fallback)
- **Testing**: Pytest + FastAPI TestClient

## 5. Core REST API Endpoints
- **Auth**: `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`, `PUT /api/auth/me`
- **Locations & Geocoding**: `GET /api/locations`, `GET /api/locations/search`, `GET /api/geocode/search`, `GET /api/geocode/reverse`
- **Transport**: `GET /api/transport/metro`, `GET /api/transport/metro/plan`, `GET /api/transport/bus`, `GET /api/transport/bus/plan`, `GET /api/transport/bikes`
- **Journeys & Traffic**: `POST /api/journeys/search`, `GET /api/journeys/{journey_id}`, `GET /api/traffic/route`
- **Bike & Petrol**: `GET /api/bike/models`, `POST /api/bike/models`, `POST /api/bike/calculate`, `GET /api/petrol/prices`, `GET /api/petrol/by-city`, `POST /api/petrol/prices`
- **Budget & Expenses**: `GET /api/budget`, `POST /api/budget`, `GET /api/budget/summary`, `POST /api/expenses`, `GET /api/expenses`, `DELETE /api/expenses/{expense_id}`
- **History, Favourites & Preferences**: `GET /api/history`, `DELETE /api/history/{journey_id}`, `GET /api/favourites`, `POST /api/favourites`, `DELETE /api/favourites/{favourite_id}`, `GET /api/preferences`, `PUT /api/preferences`, `PUT /api/preferences/language`

## 6. Local Development
### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python run.py
```
Swagger docs: `http://localhost:8000/docs`

### Frontend
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
Web app: `http://localhost:5173` (Vite automatically proxies `/api/*` to `http://127.0.0.1:8000` in dev mode).

## 7. Deployment
See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for Render + Vercel setup, environment variables, CORS configuration, and SQLite persistent disk guidance.

## 8. Transparency Notice
- Hyderabad Metro & TSRTC bus schedules, stops, and fares use curated reference datasets (not live train/bus GPS tracking).
- Road traffic visualization requires a valid traffic API credential (`MAPBOX_ACCESS_TOKEN`); otherwise road traffic is marked unavailable.
- Petrol prices are configurable city fallbacks or user-entered manual rates unless `PETROL_API_URL` & `PETROL_API_KEY` are configured.
