"use client";

import { useEffect, useState } from "react";
import { PageHeader } from "@/components/PageHeader";
import { api, BacktestRow } from "@/lib/api";

export default function BacktestPage() {
  const [rows, setRows] = useState<BacktestRow[]>([]);

  useEffect(() => {
    api.backtest().then(setRows).catch(console.error);
  }, []);

  const best = rows.reduce((a, b) => ((a?.auc ?? 0) > (b?.auc ?? 0) ? a : b), rows[0]);
  const maxAuc = Math.max(...rows.map((r) => r.auc ?? 0), 0.5);

  return (
    <div className="space-y-8">
      <PageHeader title="Validation" subtitle="Out-of-sample · train ≤2022 · test 2023+" />

      <div className="card space-y-4">
        <h2 className="section-title">AUC</h2>
        {rows.map((r) => {
          const pct = ((r.auc ?? 0) / maxAuc) * 100;
          const isBest = r.model === best?.model;
          return (
            <div key={r.model} className="space-y-1">
              <div className="flex justify-between text-sm">
                <span className={`font-medium ${isBest ? "text-blue-300" : "text-slate-300"}`}>
                  {r.model}
                </span>
                <span className="font-mono text-slate-400">{r.auc?.toFixed(3)}</span>
              </div>
              <div className="h-3 overflow-hidden rounded-full bg-slate-800">
                <div
                  className={`h-full rounded-full ${isBest ? "bg-blue-500" : "bg-slate-600"}`}
                  style={{ width: `${pct}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>

      <div className="card overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-700 text-slate-400">
            <tr>
              <th className="pb-3 pr-4">Model</th>
              <th className="pb-3 pr-4">AUC</th>
              <th className="pb-3 pr-4">Precision</th>
              <th className="pb-3 pr-4">Recall</th>
              <th className="pb-3 pr-4">Lead (wk)</th>
              <th className="pb-3">N</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.model} className="border-b border-slate-800">
                <td className="py-3 font-medium">{r.model}</td>
                <td className="py-3 font-mono">{r.auc?.toFixed(3) ?? "—"}</td>
                <td className="py-3 font-mono">{r.precision_score?.toFixed(3) ?? "—"}</td>
                <td className="py-3 font-mono">{r.recall?.toFixed(3) ?? "—"}</td>
                <td className="py-3 font-mono">{r.lead_weeks_mean?.toFixed(1) ?? "—"}</td>
                <td className="py-3">{r.n_obs}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
