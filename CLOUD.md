# ESI-EWS — Global cloud architecture

**Accessible everywhere. Your Mac is not required.**

```
  Anyone, anywhere
        │
        ▼
  esi-ews.pages.dev          ← Cloudflare Pages (global CDN)
        │
        │  live API calls
        ▼
  esi-ews-api.onrender.com   ← Render (cloud server)
        │
        │  every Friday + on startup
        ▼
  Yahoo Finance (free real data)
```

## What runs where

| Part | Where | Your Mac? |
|------|-------|-----------|
| Website (dashboard, charts) | Cloudflare Pages | No |
| Model + database + refresh | Render (free tier) | No |
| Market data | Yahoo Finance | No |

## One-time setup (no GitHub)

### 1. Deploy the API to Render

1. Go to [render.com](https://render.com) and sign up (free).
2. **New → Web Service**.
3. Choose **Deploy from Git** OR upload this folder — if you prefer no Git at all:
   - Install Render CLI: `npm install -g render-cli` or use dashboard **Docker** deploy
   - Use the `Dockerfile` in this folder
4. Service name: `esi-ews-api`
5. After deploy, copy your URL (e.g. `https://esi-ews-api.onrender.com`).

### 2. Point the frontend at your API

Edit `frontend/.env.production`:

```
NEXT_PUBLIC_API_URL=https://YOUR-SERVICE.onrender.com
```

### 3. Deploy frontend to Cloudflare

```bash
cd esi
./deploy.sh
```

Done. Open **https://esi-ews.pages.dev** from any device — it calls the cloud API.

## Auto-refresh (cloud, not Mac)

The API on Render automatically:

- Fetches real Yahoo data **on startup**
- Re-runs every **Friday 12:00 UTC**

No cron on your Mac. No GitHub.

## Check it's working

```bash
curl https://esi-ews-api.onrender.com/health
curl https://esi-ews-api.onrender.com/api/esi/current
```

`health` shows last refresh time and whether data is real (`mock_data: false`).
