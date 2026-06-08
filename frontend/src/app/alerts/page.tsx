"use client";

import { useEffect, useState } from "react";
import { AlertBadge } from "@/components/AlertBadge";
import { PageHeader } from "@/components/PageHeader";
import { api } from "@/lib/api";

type Alert = {
  date: string;
  alert_level: string;
  probability: number;
  esi: number;
  crowding: number;
  note: string;
};

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<Alert[]>([]);

  useEffect(() => {
    api.alerts().then(setAlerts).catch(console.error);
  }, []);

  const elevated = alerts.filter((a) => a.alert_level === "elevated").length;
  const high = alerts.filter((a) => a.alert_level === "high").length;

  return (
    <div className="space-y-8">
      <PageHeader title="Alerts" subtitle="Elevated & high risk · last 2 years" />

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="card text-center">
          <p className="label">Total</p>
          <p className="mt-2 text-3xl font-bold text-white">{alerts.length}</p>
        </div>
        <div className="card text-center">
          <p className="label">Elevated</p>
          <p className="mt-2 text-3xl font-bold text-orange-400">{elevated}</p>
        </div>
        <div className="card text-center">
          <p className="label">High</p>
          <p className="mt-2 text-3xl font-bold text-red-400">{high}</p>
        </div>
      </div>

      {alerts.length === 0 ? (
        <div className="card text-center text-slate-500">No alerts in this period.</div>
      ) : (
        <div className="space-y-3">
          {alerts.map((a) => (
            <div
              key={a.date}
              className={`card flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between ${
                a.alert_level === "high" ? "border-red-500/30" : "border-orange-500/20"
              }`}
            >
              <div className="flex items-center gap-3">
                <span className="text-lg font-semibold text-white">{a.date}</span>
                <AlertBadge level={a.alert_level} />
              </div>
              <div className="flex gap-6 text-sm">
                <div>
                  <p className="label">P(stress)</p>
                  <p className="text-xl font-bold text-blue-300">{(a.probability * 100).toFixed(0)}%</p>
                </div>
                <div>
                  <p className="label">ESI</p>
                  <p className="font-mono text-slate-300">{a.esi.toFixed(2)}</p>
                </div>
                <div>
                  <p className="label">Crowding</p>
                  <p className="font-mono text-slate-300">{a.crowding.toFixed(2)}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
