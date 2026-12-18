# BriefReady

BriefReady turns unstructured client requests (pasted text, PDFs, and DOCX files) into editable, evidence-grounded project briefs across three stages: intake, evidence verification, and team alignment.

<p align="center">
  <img src="docs/images/briefready-poster.png" alt="BriefReady: client requests into verified, team-ready project briefs" width="700">
</p>

## Overview & Features

- **Authentication & Workspaces**: Email/password registration and login with PBKDF2-SHA256 password hashing and signed HS256 bearer tokens (`7`-day expiry). A personal workspace is created at signup, and users can create, discover, and join team workspaces. An optional Google OAuth endpoint (`/auth/google`) is ready when `GOOGLE_CLIENT_ID` is configured.
- **Document Extraction**: Extracts selectable text from PDF (`pypdf`, annotated with `[Page N]`) and DOCX (`python-docx`) uploads up to `MAX_UPLOAD_MB` (default `15` MB).
- **Evidence-Grounded AI Analysis**: Uses Google Gemini (`/ai/analyze`) to extract structured brief fields (`project`, `objective`, `audience`, `scope`, `timing`, `constraints`, `tone`, `channels`, `deliverables`), then verifies every generated quote as an exact contiguous substring of the source text. Unmatched quotes are excluded and reported in `rejected_evidence`, alongside `evidence_coverage`, `missing`, `ambiguities`, `conflicts`, and prioritized client `questions`.
- **Brief Lifecycle & Collaboration**: Create and edit briefs with automatic version snapshots (`/briefs/{bid}/versions`), comments (`/briefs/{bid}/comments`), and status transitions (`draft` → `in_review` / `changes_requested` → `approved`).
- **Approved PDF Export**: Generates a branded A4 PDF report (`/briefs/{bid}/export.pdf`) with `reportlab` for approved briefs, including verified evidence quotes.
- **Human-in-the-Loop**: Analysis responses set `human_confirmation_required: true`; a human reviewer must verify brief accuracy before approval.

## Tech Stack

- **Frontend**: React 19, Vite 8, CSS
- **Backend**: FastAPI, Uvicorn, SQLAlchemy 2, Pydantic v2 (Python 3.11+)
- **Database**: SQLite (local default) / PostgreSQL via `psycopg` (Render production)
- **AI & Documents**: `google-genai` (default `gemini-2.5-flash`), `pypdf`, `python-docx`, `reportlab`
- **Deployment**: Render (backend Web Service + PostgreSQL) & Vercel (frontend SPA)

## Folder Structure

```text
briefready-round2-main/
├── backend/                     # FastAPI API (deployed to Render)
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py              # FastAPI app, SQLAlchemy models, auth, AI, PDF export
│   ├── tests/
│   │   └── test_smoke.py        # Backend smoke tests (/health + auth/workspace/brief flow)
│   ├── main.py                  # ASGI entrypoint (`from app.main import app`)
│   ├── requirements.txt         # Python dependencies
│   ├── .env.example             # Backend environment variable template
│   └── README.md                # Backend quick-run note
├── frontend/                    # React + Vite app (deployed to Vercel)
│   ├── public/                  # Static assets
│   ├── src/                     # React source (`App.jsx`, `App.css`, `index.css`, `main.jsx`, `premium.css`)
│   ├── index.html               # Vite HTML entry
│   ├── package.json             # Frontend dependencies & scripts (`dev`, `build`, `preview`)
│   ├── vite.config.js           # Vite configuration
│   └── .env.example             # Frontend environment variable template (`VITE_API_BASE_URL`)
├── START_BACKEND.bat            # Windows helper to bootstrap & run backend
├── START_FRONTEND.bat           # Windows helper to install & run frontend
├── render.yaml                  # Render Web Service blueprint
├── vercel.json                  # Vercel build & SPA rewrite config
└── README.md
```

## Local Setup

### Prerequisites

- Python 3.11+
- Node.js 20+

### 1. Backend (FastAPI)

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment:

- **Windows (PowerShell)**: `.\.venv\Scripts\Activate.ps1`
- **macOS / Linux**: `source .venv/bin/activate`

Install dependencies, configure `.env`, and start the API server:

```bash
pip install -r requirements.txt
cp .env.example .env          # On Windows PowerShell: Copy-Item .env.example .env
```

Edit `backend/.env` for local development (SQLite is used automatically if `DATABASE_URL` is omitted or set to `sqlite:///./briefready.db`), and add your `GEMINI_API_KEY` if testing `/ai/analyze`.

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

- API health check: `http://localhost:8000/health`
- Interactive API docs: `http://localhost:8000/docs`

### 2. Frontend (React + Vite)

In a second terminal:

```bash
cd frontend
npm install
cp .env.example .env          # Optional locally; defaults to http://localhost:8000
npm run dev
```

Open the local Vite URL (by default `http://localhost:5173`).

> **Windows shortcut**: You can also run `START_BACKEND.bat` and `START_FRONTEND.bat` from the repository root.

### 3. Smoke Tests

- **Backend**:
  ```bash
  cd backend
  python -m unittest discover -s tests -v
  ```
- **Frontend build check**:
  ```bash
  cd frontend
  npm run build
  ```

## Environment Variables

Never commit `.env` files or place backend secrets (`DATABASE_URL`, `JWT_SECRET`, `GEMINI_API_KEY`) in `frontend/.env` or `VITE_*` variables.

| Variable | Required | Default | Description | Where Used |
| --- | --- | --- | --- | --- |
| `DATABASE_URL` | Required on Render (Optional locally) | `sqlite:///./briefready.db` | SQLAlchemy database URL. Use Render PostgreSQL **Internal Database URL** in production (`postgres://` is auto-normalized to `postgresql+psycopg://`). | Render (`backend`) |
| `JWT_SECRET` | Required in production | Dev fallback string | Secret key for signing HS256 bearer tokens (`generateValue: true` in `render.yaml`). | Render (`backend`) |
| `GEMINI_API_KEY` | Required for `/ai/analyze` | — | Google Gemini API key used by `google-genai`. | Render (`backend`) |
| `GEMINI_MODEL` | Optional | `gemini-2.5-flash` | Gemini model ID used for brief analysis. | Render (`backend`) |
| `FRONTEND_ORIGINS` | Required in production | `http://localhost:5173` | Comma-separated list of allowed CORS origins (e.g., `https://your-app.vercel.app`). | Render (`backend`) |
| `GOOGLE_CLIENT_ID` | Optional | Empty | Google OAuth Client ID. `/auth/google` returns `501` until configured. | Render (`backend`) |
| `MAX_UPLOAD_MB` | Optional | `15` | Maximum upload size in MB for `/documents/extract`. | Render (`backend`) |
| `VITE_API_BASE_URL` | Required on Vercel (Optional locally) | `http://localhost:8000` | Public base URL of the deployed FastAPI backend (no trailing slash). | Vercel (`frontend`) |

## Deployment (Render + Vercel)

### 1. Deploy Backend on Render

You can deploy via the included `render.yaml` Blueprint or configure a Render **Web Service** manually:

1. Connect this repository in Render and create a **PostgreSQL** database in the same region.
2. Create a **Web Service** with:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path**: `/health`
3. Set the backend environment variables in Render (`DATABASE_URL` set to the PostgreSQL **Internal Database URL**, `JWT_SECRET`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `FRONTEND_ORIGINS`, and optionally `GOOGLE_CLIENT_ID` / `MAX_UPLOAD_MB`).
4. Deploy and verify `https://<your-render-service>.onrender.com/health` returns `{"status":"ok","service":"briefready-api","database":"connected"}`.

### 2. Deploy Frontend on Vercel

The root `vercel.json` is preconfigured to install and build `frontend/` and rewrite all routes to `/index.html`:

1. Import the repository in Vercel with **Root Directory** left at `./` (repository root).
2. Add the environment variable:
   - `VITE_API_BASE_URL=https://<your-render-service>.onrender.com`
3. Deploy the site.
4. Copy the exact Vercel production URL (e.g., `https://briefready.vercel.app`), set `FRONTEND_ORIGINS` on Render to that exact URL, and redeploy/restart the Render service.

## Troubleshooting

- **Render cold starts**: Free-tier Render Web Services spin down after inactivity. The first request after idle can take 30–60 seconds; hit `/health` to warm the service before demoing.
- **CORS errors in the browser**: Verify `FRONTEND_ORIGINS` on Render matches your exact Vercel origin (including `https://`, no trailing slash). Multiple origins must be comma-separated without extra invalid characters.
- **Database connection errors on Render**: Use Render's **Internal Database URL** (not External) when the API and PostgreSQL instance are in the same region. Initial tables are created automatically at startup via `Base.metadata.create_all(engine)`.
- **`503` or `502` from `/ai/analyze`**: `503` indicates `GEMINI_API_KEY` is not set on the backend. `502` indicates the Gemini API call failed or returned non-JSON output—check API key validity, billing/quota, and `GEMINI_MODEL`.
- **`422` on `/documents/extract`**: Only selectable-text `.pdf` and `.docx` files are supported. Scanned/image-only PDFs contain no extractable text and require OCR beforehand.
