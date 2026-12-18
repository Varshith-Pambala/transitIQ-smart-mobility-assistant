# TransitIQ – Smart Public Transport Planner & Journey Assistant

### "One Platform. Smarter Journeys."

## 1. Project Title

**TransitIQ – Smart Public Transport Planner & Journey Assistant**

## 2. Project Introduction

TransitIQ is a full-stack, multi-transport mobility and travel expense management platform developed using React.js, Python FastAPI, and SQLite.

The application is designed primarily for commuters in Hyderabad, Telangana, and Andhra Pradesh. It combines public transportation planning, personal bike travel cost estimation, location search, travel budget management, and regional language assistance into one platform.

The React.js frontend is deployed on **Vercel**, while the Python FastAPI backend is deployed on **Render**. Both communicate through REST APIs, with SQLite managing the application's data.

TransitIQ also integrates OpenStreetMap-based location search and OSRM road routing to support location discovery and road-distance-based journey calculations.

## 3. Project Overview

Commuters frequently switch between Hyderabad Metro Rail, TSRTC/APSRTC public buses, and personal bikes. Comparing travel time, distance, transfers, petrol consumption, and monthly budget impact across different transportation options can be difficult.

TransitIQ addresses this problem by providing a centralized mobility platform.

The application brings together:

- Multi-modal route comparison.
- Hyderabad Metro and TSRTC/APSRTC bus information.
- Personal bike petrol expense calculations.
- City-based fuel price information.
- Daily and monthly travel budget management.
- Expense tracking and journey history.
- Global OpenStreetMap location search.
- Regional language support in English, Telugu, and Hindi.

The application is designed with a React.js frontend and a FastAPI backend to provide an interactive and structured full-stack experience.

## 4. Problem Statement

Public transport routes, Metro interchanges, and personal two-wheeler petrol expenses are often scattered across disconnected applications or manual calculations.

Commuters face several challenges:

- Difficulty comparing public transport and personal vehicle travel options.
- Lack of integrated calculations for bike fuel consumption and petrol expenses.
- Difficulty finding routes and locations in one place.
- Limited awareness of daily and monthly travel expenses.
- Difficulty tracking travel budgets and previous journeys.
- Limited regional language assistance for different users.

TransitIQ aims to address these challenges through a single transportation planning and expense management platform.

## 5. Project Objectives

- Develop a responsive and user-friendly React.js web application.
- Connect the frontend to a FastAPI REST backend.
- Enable JWT-authenticated user accounts.
- Support user-specific budgets, expenses, journey history, favourites, and language preferences.
- Compare Hyderabad Metro, TSRTC/APSRTC Bus, Combined Metro + Bus, and Personal Bike routes.
- Calculate bike fuel consumption and petrol expenses using road distance and editable mileage.
- Support global place search and map-based coordinate selection through OpenStreetMap.
- Provide daily and monthly travel budget management.
- Support English, Telugu, and Hindi language preferences.
- Deploy the React frontend using Vercel and the FastAPI backend using Render.

## 6. Key Features

### 6.1 User Registration, Login & Profile

- User registration and login.
- Password hashing using bcrypt.
- JWT Bearer authentication.
- User profile management.
- User-specific application data.

### 6.2 Dashboard

- Daily and monthly spending metrics.
- Remaining travel budget.
- Budget alerts.
- Transportation mode breakdown.
- Recent journeys.
- Favourite journey shortcuts.

### 6.3 Global Location Search & Location Picker

- Search locations worldwide using OpenStreetMap Nominatim and Photon.
- Enter GPS coordinates.
- Select locations using an interactive map.
- Support location-based journey planning.

### 6.4 Hyderabad Metro Rail Planner

- Red, Blue, and Green Line station information.
- Metro station dataset containing 60 station records.
- Interchanges including Ameerpet, Parade Ground/JBS, and MGBS.
- Fare-slab estimates.
- Operating-hour information.
- Metro journey planning.

### 6.5 TSRTC / APSRTC Bus Planner

- Bus stop search.
- Curated direct and one-transfer bus corridors.
- Supported corridors include 10K, 218D, 127K, 113M, Pushpak, and intercity routes.
- Bus journey planning and route visualization.

### 6.6 Bike Journey & Petrol Expense Calculator

- Bike brand and model catalogue.
- Custom bike details.
- Fuel type selection.
- Editable bike mileage.
- Rider count selection.
- OSRM-based alternative road routes.
- One-way and round-trip calculations.
- City-based petrol price defaults.
- Estimated fuel consumption and travel expenses.

### 6.7 Daily Travel Budget Manager & Expense Tracking

- Daily and monthly budget limits.
- Travel expense recording.
- Budget threshold alerts.
- Budget exceeded notifications.
- Metro, bus, and bike expense tracking.
- 14-day spending charts.

### 6.8 Journey History & Favourites

- View previous journeys.
- Filter journey history by mode and date.
- Re-plan previous routes.
- Save favourite locations.
- Manage favourite commutes.

### 6.9 Regional Language Assistant

- English interface.
- Telugu (తెలుగు) interface.
- Hindi (हिन्दी) interface.
- User language preference management.

## 7. Updated Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React.js | Interactive user interface |
| Frontend Language | JavaScript | Application logic |
| Styling | CSS | UI design and responsiveness |
| Frontend Build Tool | Vite | Development and production builds |
| Maps | Leaflet / OpenStreetMap | Interactive maps and location display |
| Charts | Chart.js | Budget and expense visualizations |
| Backend | Python 3 | Server-side programming |
| Backend Framework | FastAPI | REST API development |
| API Server | Uvicorn | Runs the FastAPI application |
| ORM | SQLAlchemy | Database operations |
| Validation | Pydantic v2 | Request and response validation |
| Database | SQLite | Application data storage |
| API Communication | REST API, HTTP/HTTPS, JSON | Frontend-backend communication |
| Authentication | PyJWT + bcrypt | JWT authentication and password hashing |
| Location Search | Nominatim / Photon | OpenStreetMap-based geocoding |
| Road Routing | OSRM | Road distance and route calculation |
| Frontend Deployment | Vercel | React application hosting |
| Backend Deployment | Render | FastAPI backend hosting |
| Version Control | Git | Source code version management |
| Repository Hosting | GitHub | Project code hosting |

## 8. System Architecture

TransitIQ follows a decoupled client-server architecture using REST API communication.

### Frontend Layer – React.js

The React frontend is responsible for:

- Rendering application pages and components.
- Displaying forms, dashboards, maps, and charts.
- Handling user interactions.
- Collecting journey and expense information.
- Sending API requests to the backend.
- Displaying backend responses.

### Backend Layer – FastAPI

The FastAPI backend is responsible for:

- Authentication and authorization.
- API request and response validation.
- Location and transport information.
- Journey and route calculations.
- Bike fuel and petrol expense calculations.
- Budget and expense management.
- Database operations.

### Database Layer – SQLite

SQLite stores application information, including user accounts, locations, transport information, budgets, expenses, journey history, favourites, and user preferences.

### Deployment Layer

- React frontend: Vercel.
- FastAPI backend: Render.
- Database: SQLite.

The frontend and backend are deployed independently and communicate through HTTPS REST APIs.

## 9. Architecture Diagrams

### 9.1 Application Architecture

```mermaid
flowchart TD
    A[User] --> B[React.js Frontend]
    B --> C[Frontend API Service]
    C -->|HTTP Requests / JSON| D[FastAPI Backend]

    D --> E[Authentication]
    D --> F[Business Logic]
    F --> G[Location and Transport Services]
    F --> H[Journey and Bike Calculations]
    F --> I[Budget and Expense Management]

    G --> J[OpenStreetMap / OSRM]
    E --> K[SQLite Database]
    F --> K

    K --> D
    D --> C
    C --> B
    B --> L[Display Results to User]
```

### 9.2 Deployment Architecture

```mermaid
flowchart TD
    A[User Browser] --> B[Vercel]
    B --> C[React.js Frontend]

    C -->|HTTPS REST API Requests| D[Render]
    D --> E[FastAPI Backend]
    E --> F[SQLite Database]

    E --> G[OpenStreetMap Services]
    E --> H[OSRM Road Routing]

    I[GitHub Repository] --> B
    I --> D
```

## 10. Architecture Explanation

### Frontend Layer

React.js provides the interactive user interface, including pages, forms, dashboards, charts, location search, and map visualizations.

The frontend handles user interactions and communicates with the backend through API requests.

### Backend Layer

FastAPI manages authentication, input validation, route planning, bike fuel calculations, petrol price information, and budget/history operations.

### Database Layer

SQLite, accessed through SQLAlchemy ORM, stores:

- Users.
- User preferences.
- Locations.
- Metro stations.
- Bus stops.
- Transport routes.
- Bike models.
- Petrol prices.
- Budgets.
- Expenses.
- Journey history.
- Favourites.

### Communication Layer

REST APIs transfer JSON data between the React frontend and FastAPI backend.

The frontend uses the configured backend API URL to send requests.

### Deployment Layer

- Vercel hosts the React frontend.
- Render hosts the FastAPI backend.
- GitHub stores the project's source code.

## 11. Application Workflow

1. The user opens the TransitIQ web application through the Vercel deployment URL.
2. Vercel serves the React.js frontend to the user's browser.
3. The user explores the available transportation features or registers/logs in.
4. React sends the appropriate HTTP request to the FastAPI backend hosted on Render.
5. FastAPI validates the request and performs the required business logic.
6. FastAPI interacts with SQLite and external services such as OSRM or OpenStreetMap when required.
7. The backend returns structured JSON responses.
8. React processes the responses and updates the user interface.
9. Users can view route comparisons, maps, petrol estimates, budgets, charts, and journey information.

## 12. Project Folder Structure

The following represents the intended frontend-backend organization. Individual frontend file names should match the actual GitHub repository.

```text
transitIQ-smart-mobility-assistant/
│
├── frontend/                         # Active React.js Frontend (Vercel)
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── assets/
│   │   └── ...
│   ├── package.json
│   ├── vite.config.js
│   └── ...
│
├── backend/                          # FastAPI Backend (Render)
│   ├── app/
│   │   ├── api/                      # API endpoints
│   │   ├── core/                     # Configuration and security
│   │   ├── database/                 # Database configuration and seed data
│   │   ├── models/                   # SQLAlchemy database models
│   │   ├── schemas/                  # Pydantic schemas
│   │   ├── services/                 # Application services
│   │   ├── utils/                    # Utility functions
│   │   └── main.py                   # FastAPI application entry point
│   │
│   ├── tests/                        # Backend tests
│   ├── .env.example
│   ├── requirements.txt
│   └── run.py
│
├── docs/
│   └── DEPLOYMENT.md
│
├── render.yaml
├── .gitignore
├── LICENSE
└── README.md
```

## 13. Installation Requirements

### Software Requirements

- Python 3.10 or later, compatible with the backend dependencies.
- Node.js and npm.
- Git.
- Visual Studio Code or another code editor.
- Modern web browser.

### Frontend Requirements

- React.js.
- JavaScript.
- Vite.
- Required npm packages listed in `frontend/package.json`.

### Backend Requirements

- Python.
- FastAPI.
- Uvicorn.
- SQLAlchemy.
- Pydantic.
- SQLite.
- Required Python packages listed in `backend/requirements.txt`.

## 14. Local Setup Instructions

### Clone the GitHub Repository

```bash
git clone https://github.com/Varshith-Pambala/transitIQ-smart-mobility-assistant.git
```

Navigate into the project:

```bash
cd transitIQ-smart-mobility-assistant
```

## 15. How to Run the React Frontend

Open a terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install the required dependencies:

```bash
npm install
```

Create a `.env` file inside the frontend directory:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the React development server:

```bash
npm run dev
```

Open the local URL displayed in the terminal. For a typical Vite configuration:

```text
http://localhost:5173
```

The frontend will communicate with the locally running FastAPI backend.

## 16. How to Run the FastAPI Backend

Open a second terminal and navigate to the backend directory:

```bash
cd backend
```

Create a Python virtual environment:

```bash
py -m venv .venv
```

Activate the virtual environment in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Configure the required local environment variables in `.env`.

Start the backend:

```bash
python run.py
```

Alternatively, if the application uses the standard Uvicorn entry point:

```bash
uvicorn app.main:app --reload --port 8000
```

Backend URL:

```text
http://127.0.0.1:8000
```

FastAPI Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

### Run Backend Automated Tests

```bash
pytest -v
```

## 17. API Integration

The React frontend communicates with the FastAPI backend through REST API endpoints.

The backend provides API functionality for the following modules:

### Health

- `GET /health`

### Authentication

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `PUT /api/auth/me`

### Locations and Geocoding

- `GET /api/locations`
- `GET /api/locations/search`
- `GET /api/geocode/search`
- `GET /api/geocode/reverse`

### Transportation

- `GET /api/transport/metro`
- `GET /api/transport/metro/plan`
- `GET /api/transport/bus`
- `GET /api/transport/bus/plan`
- `GET /api/transport/bikes`

### Journeys and Traffic

- `POST /api/journeys/search`
- `GET /api/journeys/{journey_id}`
- `GET /api/traffic/route`

### Bike and Petrol

- `GET /api/bike/models`
- `POST /api/bike/models`
- `POST /api/bike/calculate`
- `GET /api/petrol/prices`
- `GET /api/petrol/by-city`
- `POST /api/petrol/prices`

### Budget and Expenses

- `GET /api/budget`
- `POST /api/budget`
- `GET /api/budget/summary`
- `POST /api/expenses`
- `GET /api/expenses`
- `DELETE /api/expenses/{expense_id}`

### History and Favourites

- `GET /api/history`
- `DELETE /api/history/{journey_id}`
- `GET /api/favourites`
- `POST /api/favourites`
- `DELETE /api/favourites/{favourite_id}`

### Preferences

- `GET /api/preferences`
- `PUT /api/preferences`
- `GET /api/preferences/language`
- `PUT /api/preferences/language`

The complete API documentation is available through FastAPI Swagger UI.

## 18. Authentication Workflow

TransitIQ uses JWT authentication and bcrypt password hashing.

The authentication workflow is:

1. The user registers through the React frontend using `/api/auth/register`.
2. FastAPI validates the registration information.
3. Passwords are hashed using bcrypt before storage.
4. The user logs in through `/api/auth/login`.
5. FastAPI verifies the submitted credentials.
6. The backend issues a signed JWT access token.
7. The frontend manages the authenticated user session according to the implemented authentication logic.
8. Protected API requests include the required authorization information:

```http
Authorization: Bearer <token>
```

9. FastAPI validates the JWT signature and expiration.
10. Protected data operations are scoped to the authenticated user.

## 19. Database Structure

TransitIQ uses SQLite with SQLAlchemy ORM to manage relational application data.

The database contains 12 main tables:

| Table | Purpose |
|---|---|
| users | User account information |
| user_preferences | Language and user settings |
| locations | Location information |
| metro_stations | Metro station records |
| bus_stops | Bus stop information |
| transport_routes | Transportation route records |
| bike_models | Bike model information |
| petrol_prices | Petrol price information |
| budgets | User travel budgets |
| expenses | Travel expense records |
| journey_history | Previous journey information |
| favourites | Saved favourite locations and journeys |

The database and seed data are initialized through the backend database initialization process.

## 20. Environment Variables and Secrets

Environment variables configure the frontend and backend for local development and production deployment.

### React Frontend

File:

```text
frontend/.env
```

Local development:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Production configuration in Vercel:

```env
VITE_API_BASE_URL=https://transitiq-backend-42m3.onrender.com
```

The Vercel environment variable must be configured for the relevant deployment environment. Redeploy after changing it.

**Security:** Never store private credentials, backend secret keys, or database passwords in frontend variables beginning with `VITE_`.

### FastAPI Backend

File:

```text
backend/.env
```

Example configuration:

```env
ENVIRONMENT=development
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///./transitiq.db
CORS_ORIGINS=http://localhost:5173,https://transit-iq-smart-mobility-assistant.vercel.app
OSRM_BASE_URL=your-osrm-base-url
NOMINATIM_BASE_URL=your-nominatim-base-url
PHOTON_BASE_URL=your-photon-base-url
```

Additional optional settings may include:

- `TRAFFIC_API_PROVIDER`
- `MAPBOX_ACCESS_TOKEN`
- `PETROL_API_URL`
- `PETROL_API_KEY`

Use the exact variable names expected by the backend configuration. Never commit `.env` files containing real secrets to GitHub.

## 21. Deployment Architecture

TransitIQ uses two separate cloud deployment platforms.

### 21.1 Frontend Deployment – Vercel

**What is Vercel?**

Vercel is a cloud platform used to build, deploy, and host frontend web applications.

It supports modern frontend technologies such as React.js and Vite.

In TransitIQ, Vercel hosts the React.js application and provides a public URL through which users can access the platform.

**How Vercel Works in TransitIQ**

1. The TransitIQ source code is maintained in GitHub.
2. The GitHub repository is connected to Vercel.
3. Vercel accesses the configured frontend project directory.
4. Vercel installs the frontend dependencies.
5. Vercel builds the React application.
6. Vercel deploys the production frontend.
7. Users access the application through the Vercel URL.

**Automatic Deployment**

When changes are pushed to the connected GitHub production branch, Vercel can automatically build and deploy the updated frontend.

This simplifies application updates without manually uploading frontend files.

**Frontend Configuration**

- Hosting platform: Vercel.
- Frontend directory: `frontend/`.
- Environment variable: `VITE_API_BASE_URL`.
- Backend API URL: `https://transitiq-backend-42m3.onrender.com`.

### 21.2 Backend Deployment – Render

Render hosts the FastAPI backend.

Deployment configuration:

- Root Directory: `backend`
- Build Command:

```bash
pip install -r requirements.txt
```

- Start Command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Render provides a public backend URL that the Vercel frontend uses for API communication.

### 21.3 Frontend and Backend Connection

The production communication flow is:

```text
User Browser
     |
     v
React Frontend (Vercel)
     |
     | HTTPS REST API Requests
     v
FastAPI Backend (Render)
     |
     v
SQLite Database
```

The frontend uses `VITE_API_BASE_URL` to identify the backend API address.

The backend processes the requests and returns JSON responses to the frontend.

## 22. Vercel Deployment Configuration

To deploy the React frontend:

1. Push the project to GitHub.
2. Open Vercel and sign in using GitHub.
3. Import the TransitIQ GitHub repository.
4. Configure the frontend project directory as `frontend`.
5. Select the appropriate framework preset for the React/Vite application.
6. Configure the build command according to the frontend project, typically `npm run build`.
7. Configure the output directory according to the Vite configuration, typically `dist`.
8. Add the production environment variable:

```env
VITE_API_BASE_URL=https://transitiq-backend-42m3.onrender.com
```

9. Deploy the application.
10. Open the generated Vercel URL and verify frontend functionality.

Vercel can also automatically redeploy the application when new changes are pushed to the connected GitHub branch.

## 23. Render Backend Deployment

The FastAPI backend is deployed on Render.

### Deployment Configuration

| Setting | Value |
|---|---|
| Root Directory | `backend` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |

### Production Environment Variables

Configure the actual backend environment variables in the Render dashboard.

Example:

```env
ENVIRONMENT=production
SECRET_KEY=<strong-random-secret>
DATABASE_URL=sqlite:////var/data/transitiq.db
CORS_ORIGINS=http://localhost:5173,https://transit-iq-smart-mobility-assistant.vercel.app
```

**SQLite Persistence:** If the backend uses `/var/data/transitiq.db`, the Render service must have a persistent disk mounted at `/var/data`. Without persistent storage, SQLite data can be lost when an instance is replaced or restarted.

**CORS Configuration:** The FastAPI backend must allow the deployed Vercel frontend origin and the local React development origin.

After deployment, verify the backend using:

```text
https://transitiq-backend-42m3.onrender.com/health
```

Swagger documentation:

```text
https://transitiq-backend-42m3.onrender.com/docs
```

## 24. GitHub Repository

TransitIQ source code is maintained in GitHub.

**Repository:**

https://github.com/Varshith-Pambala/transitIQ-smart-mobility-assistant

GitHub is used for:

- Source code management.
- Version control.
- Project documentation.
- Collaboration and maintenance.
- Vercel and Render deployment integration.

## 25. Live Application Links

| Component | Deployment | Link |
|---|---|---|
| React Frontend | Vercel | https://transit-iq-smart-mobility-assistant.vercel.app/ |
| FastAPI Backend | Render | https://transitiq-backend-42m3.onrender.com |
| API Documentation | FastAPI Swagger | https://transitiq-backend-42m3.onrender.com/docs |
| Source Code | GitHub | https://github.com/Varshith-Pambala/transitIQ-smart-mobility-assistant |

## 26. Future Enhancements

- Real-time GTFS/transit feed integration for Hyderabad Metro Rail and TSRTC buses when official data sources are available.
- Live regional fuel price API integration.
- Improved route optimization and transport comparison.
- Expanded public transport coverage for additional cities.
- CSV/PDF monthly travel expense report downloads.
- Enhanced journey recommendations.
- Improved regional language support.

## 27. Conclusion

TransitIQ is a full-stack smart mobility and travel expense management platform designed to simplify everyday transportation planning.

By integrating React.js, FastAPI, SQLite, OpenStreetMap, and OSRM, the application brings multiple transportation and expense-management features into one platform.

The React frontend is deployed on Vercel, while the FastAPI backend is hosted on Render. Their REST API integration enables the frontend to access backend functionality and database information through a centralized application.

TransitIQ demonstrates practical implementation of frontend development, backend API development, database management, authentication, external service integration, GitHub version control, and cloud deployment.

---

**Project:** TransitIQ – Smart Public Transport Planner & Journey Assistant

**Frontend:** React.js | Vite | Vercel

**Backend:** Python | FastAPI | Render

**Database:** SQLite

**Maps and Routing:** OpenStreetMap | OSRM

**Version Control:** Git | GitHub

**Tagline:** One Platform. Smarter Journeys.