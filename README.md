<div align="center">

# NEXUS — AI Content & Code Analyzer

**A full-stack platform for analyzing AI-style text, reviewing source code, finding bugs, rewriting content, and verifying understanding.**

[![React](https://img.shields.io/badge/React-18-20232A?style=flat-square&logo=react&logoColor=61DAFB)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-6-646CFF?style=flat-square&logo=vite&logoColor=white)](https://vite.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Python-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-47A248?style=flat-square&logo=mongodb&logoColor=white)](https://www.mongodb.com/)
[![Deployed on Vercel](https://img.shields.io/badge/Frontend-Vercel-000000?style=flat-square&logo=vercel&logoColor=white)](https://nexus-six-swart.vercel.app)
[![Deployed on Render](https://img.shields.io/badge/Backend-Render-46E3B7?style=flat-square&logo=render&logoColor=black)](https://nexus-backend-4765.onrender.com/api/health)

[**Live Demo**](https://nexus-six-swart.vercel.app) · [**API Health**](https://nexus-backend-4765.onrender.com/api/health) · [**API Docs**](https://nexus-backend-4765.onrender.com/docs)

</div>

---

## Overview

NEXUS is a production-deployed web application that brings together text analysis, code quality review, bug detection, content transformation, and knowledge verification in one responsive workspace.

It is designed for students, developers, and content creators who want to:

- Understand the style and quality of AI-generated or human-written text
- Review source code for bugs, code smells, and maintainability issues
- Rewrite content and code while comparing before/after results
- Test their understanding with generated questions and coding challenges
- Track analysis history and share readable reports

> **Note:** AI-likelihood scores are heuristic estimates, not proof of authorship. They are intended to support review and learning.

---

## Features

| Module | What it does |
| --- | --- |
| **Text Analysis** | Measures readability, vocabulary complexity, repetition, structure, quality signals, and estimated AI likelihood |
| **Code Analysis** | Reviews code structure, syntax, maintainability, potential bugs, code smells, and AI-style patterns |
| **Knowledge Rewriter** | Rewrites text or source code and presents a clear before/after comparison |
| **Bug Finder** | Detects common programming mistakes and suggests fixes |
| **Knowledge Verification** | Generates quizzes and coding challenges, grades submitted answers, and calculates an understanding score |
| **Uploads & History** | Supports document/code uploads, stores past analyses, and generates shareable reports with `/report/<id>` links |
| **Dashboard** | Summarizes activity, analysis counts, score trends, and recent work |
| **Authentication** | JWT-based signup/login, profile editing, password change, activity log, and email OTP password reset |
| **Admin Dashboard** | Provides platform stats, user management, and audit logs for administrator accounts |
| **Responsive UI** | Mobile sidebar, adaptive grids, scrollable tables, and layouts tested across desktop, tablet, and phone viewports |

### Supported Languages

| Language | Extensions |
| --- | --- |
| Python | `.py` |
| JavaScript / TypeScript | `.js`, `.jsx`, `.ts`, `.tsx` |
| Java | `.java` |
| C | `.c`, `.h` |
| C++ | `.cpp`, `.cc`, `.cxx`, `.hpp` |
| HTML | `.html`, `.htm` |
| CSS | `.css` |
| SQL | `.sql` |

Document uploads: `.txt`, `.md`, `.pdf`, `.docx` (up to 5 MB per file).

---

## Screenshots

| Dashboard | Text Analysis |
| --- | --- |
| ![Dashboard](docs/screenshots/dashboard.png) | ![Text Analysis](docs/screenshots/text-analysis.png) |
| **Code Analysis** | **Knowledge Rewriter** |
| ![Code Analysis](docs/screenshots/code-analysis.png) | ![Knowledge Rewriter](docs/screenshots/knowledge-rewriter.png) |

---

## Architecture

```mermaid
flowchart LR
    U[Browser<br/>Desktop / Android / iPhone] --> F[React + Vite Frontend<br/>Vercel]
    F -->|HTTPS /api| B[FastAPI Backend<br/>Render]
    B --> D[(MongoDB Atlas)]
    B --> S[Analysis Engines<br/>Text · Code · Rewriter · Verification]
    S --> AI[Optional AI Providers<br/>Gemini / OpenAI]
    B --> M[Email OTP Reset]
    M --> R[Vercel HTTPS Relay]
    R --> G[Gmail SMTP]
```

**Highlights**

- Separate frontend and backend deployments with HTTPS-only API communication
- CORS restricted to configured production origins (plus local development origins)
- Rule-based analysis works without any AI API key; Gemini/OpenAI keys are optional enhancements
- Password-reset OTPs are emailed only — never displayed on screen or returned by the API
- SMTP credentials can be stored encrypted in MongoDB and are never committed to the repository

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | React 18, Vite 6, React Router, Axios, Tailwind CSS, Framer Motion, Recharts, Lucide Icons |
| **Backend** | Python, FastAPI, Pydantic, Uvicorn, python-jose (JWT), bcrypt |
| **Database** | MongoDB Atlas with PyMongo |
| **Analysis** | Custom Python analyzers, PyMuPDF, python-docx, optional Gemini and OpenAI integrations |
| **Email** | SMTP via standard library; Node.js Vercel serverless relay with Nodemailer for hosts that block outbound SMTP |
| **Testing** | pytest, httpx |
| **Deployment** | Vercel (frontend + email relay), Render (backend), MongoDB Atlas (database) |

---

## Project Structure

```text
project nexus/
├── backend/
│   ├── app/
│   │   ├── core/          # Settings, security, dependencies
│   │   ├── db/            # MongoDB connection and indexes
│   │   ├── models/        # Pydantic schemas
│   │   ├── routers/       # auth, analyze, transform, verify, history, admin
│   │   └── services/      # Analyzers, rewriter, grader, email, audit
│   ├── tests/             # Backend test suite
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── api/               # Vercel serverless OTP email relay
│   ├── src/               # React app, pages, components, auth, API client
│   ├── package.json
│   └── .env.example
├── render.yaml            # Render backend blueprint
├── DEPLOY_README.md       # Deployment notes
└── README.md
```

---

## API Overview

| Area | Endpoints |
| --- | --- |
| **Auth** | `POST /api/auth/register`, `POST /api/auth/login`, `GET/PATCH /api/auth/me`, `GET /api/auth/activity`, `POST /api/auth/change-password`, `POST /api/auth/logout` |
| **Password Reset** | `POST /api/auth/forgot-password`, `POST /api/auth/verify-otp`, `POST /api/auth/reset-password` |
| **Analysis** | `POST /api/analyze/detect`, `POST /api/analyze/text`, `POST /api/analyze/code`, `POST /api/analyze/upload` |
| **Rewriter** | `POST /api/transform/text`, `POST /api/transform/code` |
| **Verification** | `POST /api/verify/generate`, `POST /api/verify/submit`, `GET /api/verify/attempts` |
| **History & Reports** | `GET /api/history`, `GET /api/history/summary`, `GET /api/history/{id}`, `GET /api/history/{id}/report`, `DELETE /api/history/{id}` |
| **Admin** | `GET /api/admin/stats`, `GET /api/admin/users`, `PATCH /api/admin/users/{id}/status`, `GET /api/admin/audit-logs` |
| **Health** | `GET /api/health` |

Full interactive documentation is available at `/docs` on the backend.

---

## Local Development

### Prerequisites

- Node.js 18+ and npm
- Python 3.11+ (3.12 recommended)
- MongoDB Atlas cluster or local MongoDB instance

### 1. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env with your MONGODB_URI and JWT_SECRET_KEY
uvicorn app.main:app --reload --port 8000
```

Backend runs at `http://127.0.0.1:8000`; Swagger docs at `http://127.0.0.1:8000/docs`.

### 2. Frontend

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Frontend runs at `http://127.0.0.1:5173` and proxies `/api` to the backend during development.

### Environment Variables

**Backend (`backend/.env`)**

| Variable | Required | Purpose |
| --- | --- | --- |
| `MONGODB_URI` | Yes | MongoDB connection string |
| `MONGODB_DB_NAME` | No | Database name (default `ai_content_analyzer`) |
| `JWT_SECRET_KEY` | Yes | Secret used to sign access tokens |
| `CORS_ORIGINS` | Production | Comma-separated allowed frontend origins |
| `SERVE_FRONTEND` | No | `true` to serve built frontend from FastAPI; `false` for split deployment |
| `GEMINI_API_KEY`, `GEMINI_MODEL` | No | Optional Gemini enhancement |
| `OPENAI_API_KEY`, `OPENAI_MODEL` | No | Optional OpenAI enhancement |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | For OTP email | SMTP email configuration |
| `SMTP_RELAY_URL` | For blocked SMTP hosts | HTTPS relay endpoint for OTP delivery |

**Frontend (`frontend/.env`)**

| Variable | Required | Purpose |
| --- | --- | --- |
| `VITE_API_URL` | Split deployment | Backend base URL; leave empty for same-origin `/api` |
| `VITE_API_PROXY_TARGET` | No | Local Vite dev proxy target (default `http://127.0.0.1:8000`) |

The Vercel OTP relay (`frontend/api/send-otp-email.js`) does not store SMTP credentials. The backend sends an HMAC-signed HTTPS request to `SMTP_RELAY_URL`; the relay verifies the signature using the configured SMTP password and only allows Gmail SMTP (`smtp.gmail.com` on ports `465`/`587`). Configure Gmail SMTP in the backend environment or encrypted `app_settings`, and set `SMTP_RELAY_URL` to `https://<your-vercel-domain>/api/send-otp-email`. Never commit real secrets or `.env` files.

---

## Testing & Build Validation

```powershell
# Backend tests
cd backend
.\.venv\Scripts\python.exe -m pytest -q

# Frontend production build
cd frontend
npm run build
```

---

## Deployment

### Frontend — Vercel

- Root directory: `frontend`
- Build command: `npm run build`
- Output directory: `dist`
- Add `VITE_API_URL` pointing to the Render backend
- Set the email relay environment variables for `api/send-otp-email.js`

### Backend — Render

- Use the included `render.yaml` blueprint or create a Python Web Service
- Root directory: repository root
- Build command: `pip install -r backend/requirements.txt`
- Start command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Health check: `/api/health`
- Set `MONGODB_URI`, `JWT_SECRET_KEY`, `CORS_ORIGINS` (exact Vercel origin), and `SERVE_FRONTEND=false`

> Render's free tier blocks outbound SMTP ports, so OTP email delivery uses the HTTPS relay deployed with the frontend.

---

## Security Notes

- Passwords are hashed; authentication uses signed JWT access tokens
- Password-reset OTPs are stored hashed with a short TTL
- OTPs are delivered by email only and are never returned by API responses
- SMTP configuration can be encrypted at rest in MongoDB
- Real credentials belong in host environment variables or encrypted settings — never in Git
- AI-likelihood output is an estimate and should not be treated as definitive proof

---

## Roadmap

- [ ] Expand analysis rules and language coverage
- [ ] Add richer report exports (PDF/Markdown)
- [ ] Improve accessibility and keyboard navigation
- [ ] Add batch upload and comparison views
- [ ] Add more automated end-to-end browser tests

---

## Author

**Dhanush S** — Final-Year BCA Student | Aspiring Software Developer

- GitHub: [@DhanushXLabs](https://github.com/DhanushXLabs)
- LinkedIn: [linkedin.com/in/dhanush-dev](https://www.linkedin.com/in/dhanush-dev/)
- Live App: [nexus-six-swart.vercel.app](https://nexus-six-swart.vercel.app)
- Email: [dhanushmark3000@gmail.com](mailto:dhanushmark3000@gmail.com)

---

<div align="center">

Built with care using **React, FastAPI, and MongoDB**.

</div>
