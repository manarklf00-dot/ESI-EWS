# ESI-EWS — Expectation Synchronization Early Warning System

**Global early warning** for systemic stress. Real Yahoo Finance data only.

## Architecture (accessible everywhere)

- **Website:** https://esi-ews.pages.dev (Cloudflare — global)
- **API + auto-refresh:** Cloud server on [Render](https://render.com) (see [CLOUD.md](CLOUD.md))
- **Your Mac:** not required after setup

## Quick start

1. Deploy API to Render (one time) → [CLOUD.md](CLOUD.md)
2. Deploy frontend: `./deploy.sh`
3. Open https://esi-ews.pages.dev from any device

## What it predicts

**P(systemic stress in the next ~3 months)** from expectation synchronization + crowding.

Use the **Dashboard** for today's forecast. History/Backtest validate past performance.

## Manual refresh (optional)

```bash
python refresh_data.py   # only if self-hosting API locally
```

## Data policy

Real data only. Pipeline validates Yahoo Finance prices and **refuses stale or incomplete data**. No mock data.
