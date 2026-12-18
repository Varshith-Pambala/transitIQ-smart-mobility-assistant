# TransitIQ Deployment Guide (Streamlit Community Cloud + Render + GitHub)

## 1. Important SQLite Persistence Note on Render
Render's default container filesystem is **ephemeral** (files written to `./transitiq.db` are lost when a service redeploys or restarts).
To persist SQLite data across deployments on Render:
- Use a Render **Persistent Disk** (configured in `render.yaml` at `/var/data`, available on paid Render instance plans), and set:
  `DATABASE_URL=sqlite:////var/data/transitiq.db`
- If deploying on Render's Free tier without a persistent disk, SQLite will re-initialize with seed data on cold restarts. For permanent free-tier storage in the future, switch `DATABASE_URL` to a managed PostgreSQL database.

## 2. Backend Deployment on Render
1. Push the repository to GitHub (`transitIQ-smart-mobility-assistant`).
2. In Render, open your service (`https://transitiq-backend-42m3.onrender.com`) or create a Blueprint using `render.yaml`:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Configure environment variables on Render:
   - `ENVIRONMENT=production`
   - `SECRET_KEY=<strong-random-hex-secret>`
   - `DATABASE_URL=sqlite:////var/data/transitiq.db` (if disk mounted) or `sqlite:///./transitiq.db`
   - `CORS_ORIGINS=http://localhost:8501,https://transit-iq-smart-mobility-assistant.vercel.app`
   - `CORS_ORIGIN_REGEX=^https://.*\.streamlit\.app$`
   - `NOMINATIM_BASE_URL=https://nominatim.openstreetmap.org`
   - `PHOTON_BASE_URL=https://photon.komoot.io`
   - Optional Live Traffic: `TRAFFIC_API_PROVIDER=mapbox` and `MAPBOX_ACCESS_TOKEN=<your-token>`
   - Optional Verified Petrol API: `PETROL_API_URL` and `PETROL_API_KEY`
4. Verify `https://transitiq-backend-42m3.onrender.com/health` and `/docs` after deploy.

## 3. Frontend Deployment on Streamlit Community Cloud
1. Go to [https://share.streamlit.io/](https://share.streamlit.io/) and sign in with GitHub.
2. Click **New app** -> select repository `Varshith-Pambala/transitIQ-smart-mobility-assistant`, branch `main`, and main file path:
   `streamlit_frontend/streamlit_app.py`
3. Under **Advanced settings -> Secrets**, add:
   ```toml
   API_BASE_URL = "https://transitiq-backend-42m3.onrender.com"
   ```
4. Click **Deploy!**. Streamlit Community Cloud automatically reads `streamlit_frontend/requirements.txt` and launches the app.

## 4. Troubleshooting
- **Render Free Tier Sleep**: First request after inactivity takes ~30–45 seconds; `api_client.py` uses a `45s` timeout and shows a friendly retry message if the backend is waking up.
- **CORS Mismatch**: Ensure `CORS_ORIGIN_REGEX=^https://.*\.streamlit\.app$` and `CORS_ORIGINS` are set on Render and redeployed.
- **Missing Secrets**: Locally without `.streamlit/secrets.toml`, `api_client.py` falls back cleanly to `API_BASE_URL` env var or `https://transitiq-backend-42m3.onrender.com`.
