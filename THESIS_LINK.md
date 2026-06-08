# Thesis linkage — ESI-EWS as prevention layer

## Position in the thesis

| Thesis hypothesis | Mechanism | ESI-EWS operationalization |
|-------------------|-----------|---------------------------|
| **H1** — Expectation biases self-reinforce | Agents revise beliefs in the same direction | Rising **ESI** (PCA of analyst, institutional, retail sync) |
| **H2** — Synchronization amplifies systemic exposure | Correlated expectations → joint vulnerability | High ESI + persistence (`esi_persist`) raises stress probability |
| **H3** — Synchronization × crowding → fragility | Interaction effect | Probit: P(Stress) = f(ESI, Crowding, **ESI×Crowding**) |

## Econometric specification

```
P(Stress_{t+13}) = Φ(β₀ + β₁·ESI_t + β₂·Crowding_t + β₃·ESI_t×Crowding_t + β₄·ESI_persist_t)
```

- **Estimation:** Probit (statsmodels), features standardized on train sample
- **Calibration:** Isotonic regression on train probabilities
- **Validation:** Out-of-sample AUC, precision/recall, Granger causality (ESI → ΔVXN)

## From thesis variables to deployable proxies

The thesis uses proprietary/panel data (IOp, EPS dispersion, retail sentiment). ESI-EWS maps the **same mechanism** to **free, live market proxies** so the system is deployable without data licenses:

| Thesis variable | ESI-EWS proxy (Yahoo Finance) |
|-----------------|-------------------------------|
| EPS dispersion (analyst) | Cross-sector return correlation |
| IOp / institutional ownership | HYG/LQD + SPY volume |
| Retail sentiment | VXN/VIX + IWM/SPY |
| Crowding | SPY momentum + QQQ/SPY ratio |

This is a **deliberate trade-off**: reproducibility and live deployment over exact variable replication.

## What to write in Chapter 4 (suggested paragraph)

> To translate the synchronization–crowding mechanism into an operational early warning tool, we construct the Expectation Synchronization Index — Early Warning System (ESI-EWS). Weekly agent-level synchronization proxies are combined via principal component analysis into a single ESI score; institutional crowding and their interaction enter a probit model predicting systemic stress within a thirteen-week horizon. Out-of-sample evaluation (2023–2026) yields an AUC of approximately 0.60, exceeding VIX and VXN benchmarks, and Granger tests indicate that ESI-based stress probabilities lead changes in the Nasdaq volatility index. The interaction term (H3) is not statistically significant in the free-data specification, which we attribute to proxy measurement error relative to the thesis panel; nevertheless, the system demonstrates that the thesis mechanism can be operationalized for prediction and prevention.

## Limitations (state honestly to jury)

1. Free proxies ≠ exact thesis variables
2. H3 interaction not significant at 5% (p ≈ 0.39)
3. Precision ~17% — conservative alerting, not trading signals
4. AUC 0.60 is moderate — informative, not definitive
