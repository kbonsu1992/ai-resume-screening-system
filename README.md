# AI Resume Screening System

Screen resumes using required keywords. Rejected applicants can receive an automated email parsed from their resume.

## Features

- **Keyword gate** — Accept or reject resumes based on required keywords (all or any match)
- **Email extraction** — Applicant address parsed automatically from resume text
- **Rejection emails** — SMTP notification when a resume fails keyword screening
- **Batch screening** — Up to 20 resumes (PDF, DOCX, TXT) per run
- **AI mode** (optional) — `/api/screen` endpoint for OpenAI/heuristic scoring

## Run the app

Use **scripts** so local development follows the same steps as Docker (env file → install → start).

| Step | Docker | Local |
|------|--------|-------|
| 1. Environment | `.\scripts\setup-env.ps1` | `.\scripts\setup-env.ps1` |
| 2. Install | `docker compose build` (in `docker-up`) | `.\scripts\local-setup.ps1` |
| 3. Start | `.\scripts\docker-up.ps1` | `.\scripts\local-start.ps1` |
| 4. Open UI | http://localhost:8080 | http://localhost:5173 |
| Stop | `.\scripts\docker-down.ps1` | Close terminal windows |

**Bash (Git Bash / WSL / macOS / Linux):** use `./scripts/setup-env.sh`, `./scripts/docker-up.sh`, `./scripts/local-setup.sh`, `./scripts/local-start.sh`.

Edit `.env` at the **project root** after step 1 (copy from `.env.example`) for SMTP and optional OpenAI settings.

---

### Docker (recommended)

```powershell
# From project root
.\scripts\docker-up.ps1
```

Opens **http://localhost:8080**. Nginx serves the UI and proxies `/api` and `/health` to the backend container.

```powershell
.\scripts\docker-down.ps1
```

Equivalent manual commands:

```powershell
copy .env.example .env   # if .env missing
docker compose up --build
```

---

### Local development

```powershell
# Once: create .env, venv, pip install, npm install
.\scripts\local-setup.ps1

# Each session: two terminals (backend + frontend)
.\scripts\local-start.ps1
```

| Service | URL |
|---------|-----|
| UI | http://localhost:5173 |
| API | http://localhost:8000 |
| Health | http://localhost:8000/health |

Run only one service:

```powershell
.\scripts\local-backend.ps1
.\scripts\local-frontend.ps1
```

Requires **Python 3.12+** (`py` or `python`) and **Node.js 20+** (`npm`). If those are not installed, use Docker instead.

---

## Architecture

```
Docker:
  Browser → :8080 nginx (frontend) → backend:8000

Local:
  Browser → :5173 Vite (frontend) → proxy → :8000 FastAPI (backend)
```

```
backend/      FastAPI — resume parsing, keyword match, email
frontend/     React + Vite UI
scripts/      setup-env, docker-up/down, local-setup/start
```

## API

| Endpoint | Method | Description |
|------------|--------|-------------|
| `/health` | GET | API status, AI and email flags |
| `/api/screen/keywords` | POST | Keyword accept/reject + optional rejection email |
| `/api/screen` | POST | AI/heuristic scoring (optional) |

## Configuration

All variables live in **project root** `.env` (see `.env.example`).

| Variable | Description |
|----------|-------------|
| `SMTP_*` | Required for rejection emails |
| `OPENAI_API_KEY` | Optional AI scoring on `/api/screen` |
| `CORS_ORIGINS` | Comma-separated origins (include `http://localhost:5173` for local) |

## Notes

- Resume data is processed in memory and not persisted.
- For production, add authentication, rate limits, and secure file handling.
- AI scoring is advisory; always review candidates with human judgment.
