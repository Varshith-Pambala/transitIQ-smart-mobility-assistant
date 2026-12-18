# TransitIQ – Smart Public Transport Planner & Journey Assistant

> **"One Platform. Smarter Journeys."**

---

## 1. Project Title
**TransitIQ – Smart Public Transport Planner & Journey Assistant**

## 2. Project Introduction
**TransitIQ** is a full-stack multi-transport mobility and expense management platform built with a **Python + Streamlit** frontend and a **Python + FastAPI** backend backed by **SQLite**. It is designed primarily for commuters in **Hyderabad, Telangana, and Andhra Pradesh**, with global OpenStreetMap location search and OSRM road routing.

## 3. Project Overview
Commuters frequently switch between **Hyderabad Metro Rail**, **TSRTC/APSRTC public buses**, and **personal bikes**, making it difficult to compare travel time, distance, transfers, petrol consumption, and monthly budget impact in one place. TransitIQ unifies multi-modal route comparison, bike petrol calculations, city-based fuel price tracking, daily/monthly travel budgets, and regional language support (`English`, `తెలుగు`, `हिन्दी`) into a single responsive web application.

## 4. Problem Statement
- Public transport routes, Metro interchanges, and personal two-wheeler petrol expenses are scattered across disconnected apps or manual estimates.
- Commuters lack an integrated tool that calculates personal bike fuel cost from actual road distance and editable bike mileage alongside Metro and TSRTC bus options.
- Daily and monthly commute expenses are rarely tracked against personal budget limits with regional language support.

## 5. Project Objectives
- Provide a clean, accessible **Streamlit** web interface connected to a **FastAPI** REST backend.
- Enable **JWT-authenticated** user accounts with strict user-scoped budgets, expenses, journey history, favourites, and language preferences.
- Compare **Hyderabad Metro**, **TSRTC/APSRTC Bus**, **Combined Metro + Bus**, and **Personal Bike** routes side-by-side.
- Calculate exact bike fuel consumption and petrol expenses using road routing and editable mileage.
- Support global place search and map-click coordinate selection via OpenStreetMap.

## 6. Key Features
- **User Registration, Login & Profile**: Secure `bcrypt` password hashing and JWT Bearer authentication.
- **Dashboard**: Daily and monthly spending metrics, remaining travel budget, budget alerts, mode breakdown chart, recent journeys, and favourite shortcuts.
- **Global Location Search & 3-Method Picker**: Search places worldwide via OpenStreetMap Nominatim/Photon, enter GPS coordinates, or click directly on the interactive map.
- **Hyderabad Metro Rail Planner**: Complete Red, Blue, and Green Line station dataset (60 station records) with Ameerpet, Parade Ground / JBS, and MGBS interchanges, fare-slab estimates, and operating hours.
- **TSRTC / RTC Bus Planner**: Bus stop search, curated direct and 1-transfer corridors (`10K`, `218D`, `127K`, `113M`, `Pushpak`, intercity corridors), and route visualization.
- **Bike Journey & Petrol Expense Calculator**: Bike brand/model catalog + custom bikes, fuel type, rider count (legal max 2), editable mileage, OSRM alternative road routes, one-way and round-trip calculations, and city-based petrol defaults.
- **Daily Travel Budget Manager & Expense Tracking**: Set daily/monthly limits, receive threshold/exceeded alerts, log metro/bus/bike expenses, and inspect 14-day spending charts.
- **Journey History & Favourites**: Filter past journeys by mode/date, re-plan routes, and manage saved favourite commutes.
- **Regional Language Assistant**: Switch UI labels between **English**, **Telugu (`తెలుగు`)**, and **Hindi (`हिन्दी`)** with user-persisted preferences.

## 7. Updated Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | Python, Streamlit, Folium, `streamlit-folium`, Pandas, Requests |
| **Backend** | Python 3, FastAPI, Uvicorn, SQLAlchemy, Pydantic v2 |
| **Database** | SQLite |
| **API Communication** | REST API, HTTP/HTTPS Requests, JSON |
| **Authentication** | JWT Token Authentication (`PyJWT`) + `bcrypt` password hashing |
| **Maps & Routing** | OpenStreetMap (Nominatim, Photon, OSM Tiles) + OSRM Road Routing |
| **Frontend Deployment** | Streamlit Community Cloud (`https://share.streamlit.io/`) |
| **Backend Deployment** | Render (`https://transitiq-backend-42m3.onrender.com`) |
| **Version Control** | GitHub |

## 8. System Architecture
TransitIQ follows a decoupled client–server REST architecture:
- **Streamlit** renders all pages, forms, interactive Folium maps, and charts, holding only the user's JWT session token and UI state in `st.session_state`.
- **FastAPI** exposes authenticated and public REST API endpoints, enforces request/response validation via Pydantic, runs route/bike/budget calculations, and persists user data in **SQLite**.
- All business logic and database access live strictly on the FastAPI backend—never duplicated in Streamlit.

## 9. Architecture Diagram

### Application Architecture
```mermaid
flowchart TD
    A[User] --> B[Streamlit Frontend]
    B -->|HTTP Requests / JSON| C[FastAPI Backend]
    C --> D[Authentication and Business Logic]
    D --> E[SQLite Database]
    E --> D
    D --> C
    C --> B
    B --> F[Display Results to User]
```

### Deployment Architecture
```mermaid
flowchart LR
    A[User Browser] --> B[Streamlit Community Cloud]
    B --> C[Render FastAPI Backend]
    C --> D[SQLite Database]
    E[GitHub Repository] --> B
    E --> C
```

## 10. Architecture Explanation
- **Frontend Layer**: **Streamlit** provides the multi-page user interface, forms, charts, multi-language switching, and Folium/OpenStreetMap visualizations.
- **Backend Layer**: **FastAPI** handles JWT authentication, input validation, route planning, bike fuel math, city petrol lookups, and budget/history business logic.
- **Database Layer**: **SQLite** (via SQLAlchemy ORM) stores users, curated locations, Metro stations, bus stops/routes, bike models, petrol prices, budgets, expenses, journey history, favourites, and user preferences.
- **Communication Layer**: **REST APIs** transfer authenticated JSON payloads over HTTPS between `streamlit_frontend/api_client.py` and FastAPI.
- **Deployment Layer**: **Streamlit Community Cloud** hosts the Python frontend (`streamlit_frontend/streamlit_app.py`), and **Render** hosts the FastAPI backend (`backend/`).

## 11. Application Workflow
1. User opens the Streamlit web application and browses Home, Journey Planner, Metro, Bus, or Bike & Petrol features (or registers/logs in for personal tracking).
2. On Login or Registration, FastAPI verifies credentials (`bcrypt`), issues a JWT token, and Streamlit stores the token in `st.session_state`.
3. User searches locations worldwide or chooses Hyderabad Metro/TSRTC hubs and submits a journey or bike calculation request.
4. `api_client.py` sends an HTTP/JSON request (with `Authorization: Bearer <token>` when signed in) to FastAPI on Render.
5. FastAPI queries SQLite (and OSRM / Nominatim when needed), computes routes/fares/fuel costs, and returns structured JSON.
6. Streamlit displays route comparisons, interactive maps, charts, and budget warnings to the user.

## 12. Project Folder Structure
```text
transitIQ-smart-mobility-assistant/
│
├── streamlit_frontend/               # Active Python + Streamlit Frontend (Streamlit Community Cloud)
│   ├── .streamlit/
│   │   ├── config.toml               # TransitIQ green theme
│   │   └── secrets.toml.example      # Example API_BASE_URL secret template
│   ├── assets/
│   │   └── hyderabad-hero.jpg        # Hyderabad Metro, Bus & Rider hero visual
│   ├── components/
│   │   ├── auth_ui.py                # Login, Register & session sync
│   │   ├── location_picker.py        # 3-method location input (Global Search, Hub, Coords/Map)
│   │   └── map_view.py               # Interactive Folium + OpenStreetMap map
│   ├── locales/                      # Structured EN / TE / HI translation JSON files
│   ├── views/                        # Home, Dashboard, Journey Planner, Metro, Bus, Bike/Petrol, Budget, History/Favourites, Profile
│   ├── api_client.py                 # Centralized REST API client (requests + JWT + error handling)
│   ├── i18n_helper.py                # Multi-language translation loader
│   ├── requirements.txt              # Streamlit dependencies
│   └── streamlit_app.py              # Main Streamlit entry point
│
├── backend/                          # FastAPI Backend (Deployed on Render)
│   ├── app/
│   │   ├── api/                      # Auth, Locations/Geocode, Transport, Journeys, Bike/Petrol, Budget/Expenses, History/Favourites, Preferences
│   │   ├── core/                     # Config & bcrypt/PyJWT security
│   │   ├── database/                 # SQLAlchemy session, SQLite migrations, seed data
│   │   ├── models/                   # 12 SQLite ORM tables
│   │   ├── schemas/                  # Pydantic v2 schemas
│   │   ├── services/                 # Geocoding, Routing, Bike, Petrol, Traffic services
│   │   ├── utils/                    # Haversine & OSRM road routing
│   │   └── main.py                   # FastAPI application & CORS configuration
│   ├── tests/                        # Pytest backend test suite
│   ├── .env.example
│   ├── requirements.txt
│   └── run.py
│
├── frontend/                         # Preserved legacy React.js frontend (kept for reference during transition)
├── docs/
│   └── DEPLOYMENT.md
├── render.yaml
├── .gitignore
├── LICENSE
└── README.md
```

## 13. Installation Requirements
- **Python**: `3.10+` (verified on Python `3.14`)
- **pip** and `venv`
- **Git**

## 14. Local Setup Instructions
```powershell
git clone https://github.com/Varshith-Pambala/transitIQ-smart-mobility-assistant.git
cd transitIQ-smart-mobility-assistant
```

## 15. How to Run Streamlit Frontend
1. Open a terminal and navigate to `streamlit_frontend`:
```powershell
cd streamlit_frontend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```
2. *(Optional for local backend)* Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and set:
```toml
API_BASE_URL = "http://127.0.0.1:8000"
```
*(If `.streamlit/secrets.toml` is omitted, Streamlit defaults to `https://transitiq-backend-42m3.onrender.com`.)*
3. Start Streamlit:
```powershell
streamlit run streamlit_app.py
```
Open `http://localhost:8501`.

## 16. How to Run FastAPI Backend
1. Open a second terminal and navigate to `backend`:
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python run.py
```
Backend runs at `http://127.0.0.1:8000` and Swagger UI at `http://127.0.0.1:8000/docs`.

Run backend automated tests:
```powershell
pytest -v
```

## 17. API Integration
`streamlit_frontend/api_client.py` integrates directly with the FastAPI REST endpoints:
- **Health**: `GET /health`
- **Auth**: `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`, `PUT /api/auth/me`
- **Locations & Geocoding**: `GET /api/locations`, `GET /api/locations/search`, `GET /api/geocode/search`, `GET /api/geocode/reverse`
- **Transport**: `GET /api/transport/metro`, `GET /api/transport/metro/plan`, `GET /api/transport/bus`, `GET /api/transport/bus/plan`, `GET /api/transport/bikes`
- **Journeys & Traffic**: `POST /api/journeys/search`, `GET /api/journeys/{journey_id}`, `GET /api/traffic/route`
- **Bike & Petrol**: `GET /api/bike/models`, `POST /api/bike/models`, `POST /api/bike/calculate`, `GET /api/petrol/prices`, `GET /api/petrol/by-city`, `POST /api/petrol/prices`
- **Budget & Expenses**: `GET /api/budget`, `POST /api/budget`, `GET /api/budget/summary`, `POST /api/expenses`, `GET /api/expenses`, `DELETE /api/expenses/{expense_id}`
- **History & Favourites**: `GET /api/history`, `DELETE /api/history/{journey_id}`, `GET /api/favourites`, `POST /api/favourites`, `DELETE /api/favourites/{favourite_id}`
- **Preferences**: `GET /api/preferences`, `PUT /api/preferences`, `GET /api/preferences/language`, `PUT /api/preferences/language`

## 18. Authentication Workflow
1. User registers (`/api/auth/register`) or logs in (`/api/auth/login`) from the Streamlit UI.
2. FastAPI hashes/verifies passwords using `bcrypt` and returns a signed JWT `access_token` (`PyJWT`).
3. Streamlit stores `auth_token` and `current_user` in `st.session_state`.
4. Every protected request includes `Authorization: Bearer <token>` in headers.
5. FastAPI's `get_current_user` dependency validates the JWT signature and expiry and scopes all budget, expense, history, and favourite queries to `current_user.id`.

## 19. Database Structure
SQLite (`transitiq.db`) via SQLAlchemy manages 12 relational tables:
- `users`, `user_preferences`
- `locations`, `metro_stations`, `bus_stops`, `transport_routes`
- `bike_models`, `petrol_prices`
- `budgets`, `expenses`
- `journey_history`, `favourites`

Tables and seed data initialize automatically on backend startup via `initialize_database()`.

## 20. Environment Variables and Secrets
- **Streamlit Frontend (`streamlit_frontend/.streamlit/secrets.toml` — never commit)**:
  - `API_BASE_URL` — URL of the deployed Render FastAPI backend (`https://transitiq-backend-42m3.onrender.com`).
- **FastAPI Backend (`backend/.env` — never commit)**:
  - `ENVIRONMENT` (`development` or `production`)
  - `SECRET_KEY` (strong random secret in production)
  - `DATABASE_URL` (`sqlite:///./transitiq.db` locally or `sqlite:////var/data/transitiq.db` on Render persistent disk)
  - `CORS_ORIGINS` (comma-separated allowed origins)
  - `CORS_ORIGIN_REGEX` (e.g. `^https://.*\.streamlit\.app$`)
  - `OSRM_BASE_URL`, `NOMINATIM_BASE_URL`, `PHOTON_BASE_URL`
  - Optional: `TRAFFIC_API_PROVIDER`, `MAPBOX_ACCESS_TOKEN`, `PETROL_API_URL`, `PETROL_API_KEY`

## 21. Deployment Architecture
- **Frontend**: Hosted on **Streamlit Community Cloud** directly from GitHub (`streamlit_frontend/streamlit_app.py`).
- **Backend**: Hosted on **Render** (`backend/`), serving FastAPI via Uvicorn with SQLite storage.

## 22. Streamlit Community Cloud Deployment
1. Push your updated repository to GitHub (`https://github.com/Varshith-Pambala/transitIQ-smart-mobility-assistant`).
2. Visit [https://share.streamlit.io/](https://share.streamlit.io/) and sign in with GitHub.
3. Click **New app** and select:
   - **Repository**: `Varshith-Pambala/transitIQ-smart-mobility-assistant`
   - **Branch**: `main`
   - **Main file path**: `streamlit_frontend/streamlit_app.py`
4. Open **Advanced settings -> Secrets** and add:
   ```toml
   API_BASE_URL = "https://transitiq-backend-42m3.onrender.com"
   ```
5. Click **Deploy!** (Streamlit Community Cloud installs `streamlit_frontend/requirements.txt` automatically).
6. After deployment succeeds, copy your generated `https://<your-app>.streamlit.app` URL and add it to the **Live Application Links** section below.

## 23. Render Backend Deployment
1. In Render, deploy from `backend/` using [render.yaml](render.yaml) or a Web Service:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
2. Set production environment variables on Render:
   - `ENVIRONMENT=production`
   - `SECRET_KEY=<strong-random-hex-secret>`
   - `DATABASE_URL=sqlite:////var/data/transitiq.db` *(requires Render Persistent Disk; on Render Free Tier without disk, SQLite resets on cold restarts)*
   - `CORS_ORIGINS=http://localhost:8501,https://transit-iq-smart-mobility-assistant.vercel.app`
   - `CORS_ORIGIN_REGEX=^https://.*\.streamlit\.app$`
3. Verify `/health` and `/docs` after deploying.

## 24. GitHub Repository
- **Repository**: [https://github.com/Varshith-Pambala/transitIQ-smart-mobility-assistant](https://github.com/Varshith-Pambala/transitIQ-smart-mobility-assistant)

## 25. Live Application Links
- **Backend API (Render)**: [https://transitiq-backend-42m3.onrender.com](https://transitiq-backend-42m3.onrender.com)
- **Backend Swagger Docs**: [https://transitiq-backend-42m3.onrender.com/docs](https://transitiq-backend-42m3.onrender.com/docs)
- **Streamlit Frontend (Streamlit Community Cloud)**: *Pending deployment on https://share.streamlit.io/ (update this line with your live `*.streamlit.app` URL after deploying).*

## 26. Future Enhancements
- Real-time GTFS/transit feed adapter for Hyderabad Metro Rail and TSRTC buses when official APIs are available.
- Live regional fuel price API integration.
- CSV/PDF monthly travel expense report downloads inside the Streamlit Budget Manager.
