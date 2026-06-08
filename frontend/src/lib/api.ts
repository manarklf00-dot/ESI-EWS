const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "";
const API_TIMEOUT_MS = 8000;

async function fetchStatic<T>(staticFile: string): Promise<T> {
  const res = await fetch(`/data/${staticFile}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Static ${staticFile}: ${res.status}`);
  const data = await res.json();
  if (staticFile === "current.json") return (Array.isArray(data) ? data[0] : data) as T;
  if (staticFile === "components.json") return { series: data } as T;
  return data as T;
}

async function fetchApi<T>(path: string): Promise<T> {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), API_TIMEOUT_MS);
  try {
    const res = await fetch(`${API_BASE}${path}`, { cache: "no-store", signal: ctrl.signal });
    if (!res.ok) throw new Error(`API ${path}: ${res.status}`);
    return (await res.json()) as T;
  } finally {
    clearTimeout(timer);
  }
}

/** Bundled thesis JSON first (instant on Cloudflare); live API if reachable within 8s. */
async function fetchJson<T>(path: string, staticFile: string): Promise<T> {
  try {
    return await fetchStatic<T>(staticFile);
  } catch (staticErr) {
    if (!API_BASE) throw staticErr;
    return fetchApi<T>(path);
  }
}

export type CurrentScore = {
  date: string;
  esi: number;
  analyst_sync: number;
  institutional_sync: number;
  retail_sync: number;
  crowding: number;
  interaction: number;
  stress_probability: number;
  alert_level: string;
  vxn: number;
  vix: number;
};

export type HistoryRow = {
  date: string;
  esi: number;
  crowding: number;
  stress_probability: number;
  alert_level: string;
  vxn: number;
  vix: number;
};

export type ComponentRow = {
  date: string;
  esi: number;
  analyst_sync: number;
  institutional_sync: number;
  retail_sync: number;
  crowding: number;
  interaction: number;
};

export type BacktestRow = {
  model: string;
  auc: number;
  precision_score: number | null;
  recall: number | null;
  lead_weeks_mean: number | null;
  n_obs: number;
};

export type DataMeta = {
  data_source: string;
  forecast_date: string;
  exported_at: string;
  mock_data: boolean;
  market?: {
    latest_week?: string;
    latest_market_date?: string;
    n_weeks?: number;
    source?: string;
    agents?: Record<string, string>;
    validated_at?: string;
  };
  diagnostics?: {
    granger?: { conclusion: string; min_pvalue: number };
    interaction_lr?: { pvalue: number; interaction_significant: boolean };
    data_quality?: {
      overall: string;
      forecast_date: string;
      agents: Record<string, { status: string; sources: string }>;
    };
  };
  data_quality?: {
    overall: string;
    forecast_date: string;
    agents: Record<string, { status: string; sources: string }>;
  };
};

export const api = {
  meta: () => fetchJson<DataMeta>("/api/esi/meta", "meta.json"),
  current: () => fetchJson<CurrentScore>("/api/esi/current", "current.json"),
  history: () => fetchJson<HistoryRow[]>("/api/esi/history", "history.json"),
  components: () => fetchJson<{ series: ComponentRow[] }>("/api/esi/components", "components.json"),
  alerts: () =>
    fetchJson<
      {
        date: string;
        alert_level: string;
        probability: number;
        esi: number;
        crowding: number;
        interaction: number;
        note: string;
      }[]
    >("/api/esi/alerts", "alerts.json"),
  backtest: () => fetchJson<BacktestRow[]>("/api/esi/backtest", "backtest.json"),
};
