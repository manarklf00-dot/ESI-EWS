# Deploy API to Render (one-time)

## Status

| Step | Status |
|------|--------|
| Render CLI login | Done (manarklf00@gmail.com) |
| GitHub repo + push | **Blocked** — verify email first |
| Render service | Waiting for GitHub |

## Fix GitHub (2 minutes)

1. **Verify email:** https://github.com/settings/emails  
   (GitHub rejected push: "You must verify your email address")

2. **Create repo:** https://github.com/new  
   - Name: `ESI-EWS` (under `manarklf00-dot`) — **done**

3. **Push code:**
   ```bash
   cd esi
   git remote add origin https://github.com/manarklf00-dot/ESI-EWS.git
   git push -u origin main
   ```

4. **Deploy to Render:**
   ```bash
   ./deploy_render.sh
   ```

## After deploy (~5 min)

```bash
curl https://esi-ews-api.onrender.com/health
curl https://esi-ews-api.onrender.com/api/esi/current
```

Then redeploy frontend:

```bash
./deploy.sh
```

The site will use live API data instead of static snapshots.
