# Deploying ClientDesk: GitHub → Hostinger VPS (Live Production)

ClientDesk is packaged with **Docker Compose (PostgreSQL 16 + FastAPI)**, health checks, non-root container execution, and an Nginx reverse-proxy template for Hostinger VPS.

> **Important:** Shared PHP web hosting on Hostinger does **not** run Python FastAPI or PostgreSQL containers. Use a **Hostinger VPS** (Ubuntu 24.04 with Docker template).

---

## Step 1 — Push to GitHub Safely

Verify `.env` and `clientdesk.db` are **NOT** staged (both are listed in `.gitignore`):

```powershell
git init
git branch -M main
git status
git add .
git commit -m "Initial production-ready ClientDesk release"
git remote add origin https://github.com/<your-username>/clientdesk.git
git push -u origin main
```

GitHub Actions (`.github/workflows/ci.yml`) will automatically run JS syntax checks, `pytest`, and a Docker image build verification on every push.

---

## Step 2 — Set Up Your Hostinger VPS

SSH into your VPS:

```bash
ssh root@YOUR_VPS_IP
```

Install Docker, Compose plugin, Nginx, and Certbot (skip Docker if you chose Hostinger's **Ubuntu + Docker** template):

```bash
apt update && apt upgrade -y
apt install -y git curl nginx certbot python3-certbot-nginx
curl -fsSL https://get.docker.com | sh
```

---

## Step 3 — Clone & Configure Production `.env`

```bash
mkdir -p /opt/apps && cd /opt/apps
git clone https://github.com/<your-username>/clientdesk.git
cd clientdesk
cp .env.example .env
```

Generate strong secrets and update `.env`:

```bash
python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))"
python3 -c "import secrets; print('POSTGRES_PASSWORD=' + secrets.token_urlsafe(24))"
nano .env
```

Recommended production values in `.env`:

```env
APP_ENV=production
SECRET_KEY=<generated-hex-secret>
POSTGRES_PASSWORD=<generated-db-password>
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
ENABLE_DOCS=true
GROQ_API_KEY=<your-groq-api-key>
GROQ_MODEL=openai/gpt-oss-20b
AUTO_SEED_DEMO_DATA=true
APP_PORT=8000
```

> **Note:** On first boot with an empty DB, `AUTO_SEED_DEMO_DATA=true` creates the demo accounts and sample ISP data. **Change the demo passwords immediately** or set `AUTO_SEED_DEMO_DATA=false` for a clean client deployment.

---

## Step 4 — Start Containers (PostgreSQL + FastAPI)

```bash
docker compose up -d --build
docker compose ps
curl http://127.0.0.1:8000/api/health
```

Expected response:

```json
{"status":"ok","app":"ClientDesk","env":"production","database":"postgresql","database_ok":true,"ai_mode":"groq"}
```

---

## Step 5 — Domain + Free HTTPS (SSL) via Nginx

1. In Hostinger **DNS Zone**, create an `A` record pointing `@` (and `www`) to your VPS IP.
2. Install the Nginx config:
   ```bash
   cp deploy/nginx.conf /etc/nginx/sites-available/clientdesk
   sed -i 's/yourdomain.com/YOUR_REAL_DOMAIN.com/g' /etc/nginx/sites-available/clientdesk
   ln -s /etc/nginx/sites-available/clientdesk /etc/nginx/sites-enabled/
   rm -f /etc/nginx/sites-enabled/default
   nginx -t && systemctl reload nginx
   ```
3. Enable HTTPS with Let's Encrypt:
   ```bash
   certbot --nginx -d YOUR_REAL_DOMAIN.com -d www.YOUR_REAL_DOMAIN.com
   ```

---

## Step 6 — Firewall (Recommended)

```bash
ufw allow OpenSSH
ufw allow 'Nginx Full'
ufw enable
```

*(Optionally restrict `ports:` in `docker-compose.yml` to `"127.0.0.1:8000:8000"` once Nginx is active so port 8000 isn't directly exposed to the public internet.)*

---

## Updating Live After New GitHub Pushes

```bash
cd /opt/apps/clientdesk
git pull origin main
docker compose up -d --build
```

## PostgreSQL Backup Command

```bash
docker exec clientdesk-db pg_dump -U clientdesk clientdesk > backup_$(date +%F).sql
```
