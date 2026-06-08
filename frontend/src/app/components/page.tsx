"use client";

import { useEffect, useState } from "react";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { AgentCard } from "@/components/AgentCard";
import { PageHeader } from "@/components/PageHeader";
import { api, ComponentRow, CurrentScore, DataMeta } from "@/lib/api";

export default function ComponentsPage() {
  const [series, setSeries] = useState<ComponentRow[]>([]);
  const [current, setCurrent] = useState<CurrentScore | null>(null);
  const [meta, setMeta] = useState<DataMeta | null>(null);

  useEffect(() => {
    Promise.all([api.components(), api.current().catch(() => null), api.meta().catch(() => null)]).then(
      ([r, c, m]) => {
        setSeries(r.series);
        setCurrent(c);
        setMeta(m);
      }
    );
  }, []);

  const dq = meta?.data_quality ?? meta?.diagnostics?.data_quality;
  const agentQ = (key: string) => dq?.agents?.[key]?.status as "fresh" | "partial" | "fallback" | undefined;

  const latest = current ?? series[series.length - 1];

  return (
    <div className="space-y-8">
      <PageHeader title="Agent Synchronization" subtitle="Analyst · Institutional · Retail" />

      {latest && (
        <div className="grid gap-4 md:grid-cols-3">
          <AgentCard
            name="Analysts"
            role="EPS consensus"
            proxy="DoltHub dispersion · revision · upgrades"
            value={latest.analyst_sync}
            color="#34d399"
            quality={agentQ("analyst")}
          />
          <AgentCard
            name="Institutions"
            role="Ownership & flows"
            proxy="SEC 13F ΔIOp · ETF flows"
            value={latest.institutional_sync}
            color="#f97316"
            quality={agentQ("institutional")}
          />
          <AgentCard
            name="Retail"
            role="Sentiment herd"
            proxy="CBOE equity put/call"
            value={latest.retail_sync}
            color="#a78bfa"
            quality={agentQ("retail")}
          />
        </div>
      )}

      <div className="card">
        <h2 className="section-title mb-4">ESI & agents</h2>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={series.slice(-104)}>
              <CartesianGrid stroke="#334155" strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} interval="preserveStartEnd" />
              <YAxis tick={{ fontSize: 10 }} />
              <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid #475569", borderRadius: 8 }} />
              <Legend />
              <Line type="monotone" dataKey="esi" stroke="#60a5fa" name="ESI" strokeWidth={2.5} dot={false} />
              <Line type="monotone" dataKey="analyst_sync" stroke="#34d399" name="Analysts" dot={false} />
              <Line type="monotone" dataKey="institutional_sync" stroke="#f97316" name="Institutions" dot={false} />
              <Line type="monotone" dataKey="retail_sync" stroke="#a78bfa" name="Retail" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card">
        <h2 className="section-title mb-4">Crowding & interaction</h2>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={series.slice(-104)}>
              <CartesianGrid stroke="#334155" strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} interval="preserveStartEnd" />
              <YAxis tick={{ fontSize: 10 }} />
              <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid #475569", borderRadius: 8 }} />
              <Legend />
              <Line type="monotone" dataKey="crowding" stroke="#f97316" name="Crowding" dot={false} />
              <Line type="monotone" dataKey="interaction" stroke="#a78bfa" name="Interaction" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
