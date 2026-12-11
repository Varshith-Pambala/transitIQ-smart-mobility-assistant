# TransitIQ Deployment Guide (Vercel + Render + GitHub)

## 1. Important SQLite Persistence Note on Render
Render's default container filesystem is **ephemeral** (files written to `./transitiq.db` are lost when a service redeploys or restarts).
To persist SQLite data across deployments on Render:
- Use a Render **Persistent Disk** (configured in `render.yaml` at `/var/data`, available on paid Render instance plans), and set:
  `DATABASE_URL=sqlite:////var/data/transitiq.db`
- If deploying on Render's Free tier without a persistent disk, SQLite will re-initialize with seed data on cold restarts. For permanent free-tier storage in the future, switch `DATABASE_URL` to a managed PostgreSQL database.

## 2. Backend Deployment on Render
1. Push the repository to GitHub (`transitiq-smart-mobility-assistant`).
2. In Render, click **New + -> Blueprint** (to use `render.yaml`) or **New + -> Web Service** with:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Set environment variables on Render:
   - `ENVIRONMENT=production`
   - `SECRET_KEY=<strong-random-hex-secret>`
   - `DATABASE_URL=sqlite:////var/data/transitiq.db` (if disk mounted) or `sqlite:///./transitiq.db`
   - `CORS_ORIGINS=https://<your-vercel-domain>.vercel.app`
4. Verify `/health` and `/docs` after deploy.

## 3. Frontend Deployment on Vercel
1. In Vercel, import the GitHub repo `transitiq-smart-mobility-assistant`.
2. Set **Root Directory** to `frontend`.
3. Vercel auto-detects Vite (`npm run build` -> `dist`). `frontend/vercel.json` handles SPA client-side routing.
4. Add environment variable:
   - `VITE_API_BASE_URL=https://<your-render-backend>.onrender.com`
5. Deploy, copy your Vercel domain, and update `CORS_ORIGINS` on Render to match.
