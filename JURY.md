# ESI-EWS — Examiner Guide (5 minutes)

**Live demo:** https://esi-ews.pages.dev

## What this system is

An **early warning system** that estimates the probability of **systemic market stress in the next ~3 months**, based on **expectation synchronization** across market agents and **institutional crowding**.

It is the **operational prevention layer** of the thesis — not a repeat of the empirical chapter, but a tool that applies the thesis mechanism for forward-looking risk monitoring.

## How to read the dashboard (30 seconds)

| Element | Meaning |
|---------|---------|
| **P(Systemic stress — 3 months)** | Probability (0–100%) that a stress event occurs within ~13 weeks |
| **Alert level** | normal / watch / elevated / high — calibrated on training data |
| **ESI** | Expectation Synchronization Index (PCA of 3 agent layers) |
| **Crowding** | Momentum + concentration proxy (fragility partner, H3) |
| **ESI × Crowding** | Interaction term testing thesis H3 |

**Stress event definition:** VXN exceeds its 90th percentile (train period) **or** SPY drawdown exceeds 8% within the forward window.

## Three agent layers (Agents page)

| Layer | Thesis concept | Free-data proxy |
|-------|----------------|-----------------|
| Analyst | Consensus / low dispersion | Cross-sector ETF return correlation |
| Institutional | Aligned flows / ownership | HYG/LQD credit appetite + SPY volume |
| Retail | Sentiment herd | VXN/VIX fear spread + IWM/SPY small-cap beta |

## Validation (Backtest page)

- **Train:** through 2022-12-31
- **Test:** 2023 onward (out-of-sample)
- **Benchmarks:** VIX and VXN levels

**Latest results (real Yahoo Finance data):**

| Model | Test AUC |
|-------|----------|
| ESI-EWS | ~0.60 |
| VIX | ~0.53 |
| VXN | ~0.51 |

ESI-EWS **outperforms** both volatility benchmarks on out-of-sample AUC.

**Granger causality:** ESI stress probability **leads** VXN changes (p ≈ 0.02).

**H3 interaction:** Not significant at 5% in the free-data specification (p ≈ 0.39) — stated as a **limitation**; mechanism remains theoretically motivated.

## Data integrity

- **Real data only** — Yahoo Finance (VIX, VXN, SPY, sector ETFs, HYG, LQD, QQQ, IWM)
- **No mock data**
- Pipeline **refuses** to run on stale (>10 days) or incomplete data
- Forecast date shown on dashboard

## Suggested defense talking points

1. *"The dashboard shows today's forward forecast, not history. History validates past crises."*
2. *"We operationalize H1–H2 via synchronization (ESI) and H3 via the crowding interaction term."*
3. *"Out-of-sample AUC beats VIX/VXN; Granger tests support leading-indicator interpretation."*
4. *"Limitation: H3 interaction not significant with free proxies — future work with proprietary ownership data."*

## Pages

1. **Dashboard** — current forecast (start here)
2. **Agents** — decomposition of synchronization
3. **History** — validation time series
4. **Alerts** — elevated/high warnings (last 2 years)
5. **Backtest** — econometric validation table
