# Project Nexus — Deployment Preparation

**Status:** Prepared and verified locally, **NOT deployed**.
**Deployment trigger:** only start deploying when the user sends the exact phrase `unlock 17A`.

## What was fixed for deployment

- **CORS** (`backend/app/core/config.py`, `backend/app/main.py`): `CORS_ORIGINS` env var accepts comma-separated production origins or `*`. Localhost origins stay allowed for development.
- **Same-origin API** (`frontend/src/api.js`, `frontend/vite.config.js`, `frontend/.env`): frontend calls `/api` relative to its own origin; Vite proxies `/api` to the backend in dev, FastAPI serves the built app in production. No hardcoded `127.0.0.1:8000` in the production bundle.
- **Single-host serving** (`backend/app/main.py`): when `frontend/dist` exists, FastAPI serves it (including `/assets`), handles SPA fallback for `/report/<id>` and other client-side paths, and returns JSON 404 for unknown `/api/*` routes. Set `SERVE_FRONTEND=false` to host frontend separately.
- **Report route** (`frontend/src/App.jsx`): `/report/<id>` now renders a full `ReportView` fetched from `/api/history/<id>/report`, with a Back button, dark mode, and responsive cards. Previously these links 404'd.
- **Mobile/small screens** (`frontend/src/App.jsx`): app shell has `overflow-x-hidden`; bell popover uses `w-[min(20rem,calc(100vw-1.5rem))]` so it never overflows narrow phones. Existing responsive grid, mobile sidebar drawer, horizontal-scroll tables, and viewport meta tag retained.
- **Production defaults**: `DEBUG=False` by default; `.env.example` files for both backend and frontend; `render.yaml` and `Procfile` ready for single-service deployment.

## Verified

- `cd frontend && npm run build` — clean build.
- `cd backend && .venv/Scripts/python.exe -m pytest -q` — 24 passing tests, including `test_deployment.py` (static root, SPA fallback, CORS, JSON API 404).
- Local dev servers: `npm run dev` (backend 8000 + Vite 5173 with `/api` proxy).

## Deploy steps (run only after `unlock 17A`)

1. Commit and push all prepared changes to `https://github.com/DhanushXLabs/NEXUS.git`.
2. Deploy via **Render Blueprint** using `render.yaml` (or import the GitHub repo as a Python Web Service with the build/start commands in `render.yaml`).
3. Set `MONGODB_URI` (Atlas), `JWT_SECRET_KEY` (Render `generateValue`), and optionally `GEMINI_API_KEY` / `OPENAI_API_KEY` and SMTP vars in the host dashboard. Never commit `.env`.
4. Verify `GET /api/health` → `"database": "connected"`, `GET /` → React app, `GET /report/<id>` → React app, and login + one analysis from mobile and desktop browsers.
5. Consider using a clean MongoDB database instead of the current one containing ~200 test users / 267 test analyses.

## Local development

```powershell
cd "E:\Projectmark43\project nexus"
npm run dev
# App: http://127.0.0.1:5173   API: http://127.0.0.1:8000   Docs: http://127.0.0.1:8000/docs
# Admin demo login: test@example.com / Test@12345
```
