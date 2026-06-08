"use client";

import { useEffect, useState } from "react";
import { AlertBadge } from "@/components/AlertBadge";
import { MetricBar } from "@/components/MetricBar";
import { PageHeader } from "@/components/PageHeader";
import { RiskGauge } from "@/components/RiskGauge";
import { DataQualityBadge } from "@/components/DataQualityBadge";
import { StatCard } from "@/components/StatCard";
import { api, CurrentScore, DataMeta } from "@/lib/api";

const ACTIONS: Record<string, string> = {
  normal: "Markets look resilient. Maintain standard risk monitoring.",
  watch: "Synchronization is building. Review concentrated positions and liquidity buffers.",
  elevated: "Fragility elevated. Consider reducing leverage and hedging tail risk.",
  high: "High systemic stress risk. Tighten risk limits and prepare contingency plans.",
};

export default function DashboardPage() {
  const [data, setData] = useState<CurrentScore | null>(null);
  const [meta, setMeta] = useState<DataMeta | null>(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    Promise.all([api.current(), api.meta().catch(() => null)])
      .then(([current, m]) => {
        setData(current);
        setMeta(m);
      })
      .catch(() => setError(true));
  }, []);

  if (error) {
    return <div className="card text-red-400">Unable to load forecast data.</div>;
  }
  if (!data) {
    return (
      <div className="flex min-h-[40vh] items-center justify-center">
        <p className="text-slate-400">Loading…</p>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <PageHeader
        title="Systemic Risk Forecast"
        subtitle={`Week of ${data.date} · 13-week horizon`}
      />

      <div className="card-highlight grid gap-8 lg:grid-cols-2">
        <RiskGauge probability={data.stress_probability} alertLevel={data.alert_level} />
        <div className="flex flex-col justify-center space-y-4">
          <div className="flex items-center gap-3">
            <AlertBadge level={data.alert_level} />
          </div>
          <p className="text-base leading-relaxed text-slate-300">{ACTIONS[data.alert_level]}</p>
          <div className="grid grid-cols-2 gap-4 border-t border-slate-700/50 pt-4">
            <div>
              <p className="label">VIX</p>
              <p className="text-2xl font-bold text-purple-300">{data.vix?.toFixed(1)}</p>
            </div>
            <div>
              <p className="label">VXN</p>
              <p className="text-2xl font-bold text-orange-300">{data.vxn?.toFixed(1)}</p>
            </div>
          </div>
        </div>
      </div>

      <div>
        <h2 className="section-title mb-4">Model inputs</h2>
        <div className="card space-y-5">
          <MetricBar
            label="ESI"
            value={data.esi}
            description="Expectation synchronization index"
            color="#60a5fa"
          />
          <MetricBar
            label="Crowding"
            value={data.crowding}
            description="Market concentration"
            color="#f97316"
          />
          <MetricBar
            label="Interaction"
            value={data.interaction}
            description="ESI × Crowding"
            color="#a78bfa"
          />
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Horizon" value="13 weeks" description="Forward warning window" accent="blue" />
        <StatCard label="Stress event" value="VXN spike or −8%" description="Volatility or drawdown trigger" accent="orange" />
        <StatCard label="Data" value="Chapter 3 panel" description="DoltHub · SEC 13F · CBOE · ETF flows" accent="green" />
        <StatCard label="Estimator" value="Probit" description="ESI + Crowding + Interaction" accent="purple" />
      </div>

      {(meta?.data_quality || meta?.diagnostics?.data_quality) && (
        <DataQualityBadge
          overall={(meta.data_quality ?? meta.diagnostics?.data_quality)?.overall}
          agents={(meta.data_quality ?? meta.diagnostics?.data_quality)?.agents}
        />
      )}

      {meta?.market && (
        <p className="text-xs text-slate-600">Thesis data · week ending {meta.market.latest_week ?? meta.forecast_date}</p>
      )}
    </div>
  );
}
