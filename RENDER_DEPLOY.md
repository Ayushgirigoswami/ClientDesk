# Deploying ClientDesk on Render (Live with Neon PostgreSQL + Groq AI)

ClientDesk includes a ready-to-use **`render.yaml`** Blueprint and serverless-tuned **Neon PostgreSQL** pooling (`pool_pre_ping`, `pool_recycle=300`, `connect_timeout=10`) so it deploys smoothly on Render's free or paid Web Service tiers.

---

## Option A — One-Click Blueprint Deploy (Recommended)

1. Push the latest code to GitHub (`main` branch).
2. Sign in to [Render Dashboard](https://dashboard.render.com/) → **New +** → **Blueprint**.
3. Connect your GitHub repo: **`Ayushgirigoswami/ClientDesk`**.
4. Render reads `render.yaml` automatically and prompts you for only **2 secret env vars**:
   - **`DATABASE_URL`** — paste your Neon PostgreSQL connection string (pooled or direct)
   - **`GROQ_API_KEY`** — paste your Groq API key (`gsk_...`)
5. Click **Apply**. Render auto-generates `SECRET_KEY`, installs dependencies, runs `/api/health`, creates the 7 tables in Neon on startup, and seeds demo data automatically if the database is empty.

---

## Option B — Manual Web Service Setup

If you prefer **New + → Web Service**:

| Setting | Value |
| --- | --- |
| **Runtime** | `Python 3` (or `Docker`) |
| **Build Command** | `pip install --upgrade pip && pip install -r requirements.txt` |
| **Start Command** | `uvicorn app.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips='*'` |
| **Health Check Path** | `/api/health` |

Set these **Environment Variables** in Render:

| Key | Value |
| --- | --- |
| `PYTHON_VERSION` | `3.12.8` |
| `APP_ENV` | `production` |
| `SECRET_KEY` | Generate random hex (`python -c "import secrets; print(secrets.token_hex(32))"`) |
| `DATABASE_URL` | Your Neon PostgreSQL URL |
| `GROQ_API_KEY` | Your Groq API key |
| `GROQ_MODEL` | `openai/gpt-oss-20b` |
| `ENABLE_DOCS` | `true` |
| `CORS_ORIGINS` | `*` (or your Render URL: `https://clientdesk.onrender.com`) |
| `AUTO_SEED_DEMO_DATA` | `true` (change to `false` once you remove demo accounts) |

---

## Verify After Going Live

1. Open `https://<your-app>.onrender.com/api/health`:
   ```json
   {"status":"ok","app":"ClientDesk","env":"production","database":"postgresql","database_ok":true,"ai_mode":"groq"}
   ```
2. Open `https://<your-app>.onrender.com` and verify the top bar displays:
   - **`Groq: openai/gpt-oss-20b`**
   - Dashboard badge **`Neon PostgreSQL`**
3. Open `https://<your-app>.onrender.com/docs` for interactive Swagger API docs.

> **Security Tip:** After deploying publicly, update demo account passwords (`admin@clientdesk.io`, `manager@clientdesk.io`, `priya@clientdesk.io`) or restrict `CORS_ORIGINS` to your exact Render domain.
> **Free Tier Note:** Render's free web service and Neon's free compute both sleep after inactivity; the very first request after idle takes ~15–30s to wake up (`pool_pre_ping` reconnects cleanly).
