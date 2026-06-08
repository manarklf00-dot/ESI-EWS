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
import { PageHeader } from "@/components/PageHeader";
import { api, HistoryRow } from "@/lib/api";

export default function HistoryPage() {
  const [data, setData] = useState<HistoryRow[]>([]);

  useEffect(() => {
    api.history().then(setData).catch(console.error);
  }, []);

  const chartData = data.map((d) => ({
    date: d.date,
    prob: +(d.stress_probability * 100).toFixed(1),
    vxn: d.vxn,
    vix: d.vix,
  }));

  return (
    <div className="space-y-8">
      <PageHeader title="Forecast History" subtitle="Weekly stress probability vs VIX · VXN" />

      <div className="card">
        <div className="h-96">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <CartesianGrid stroke="#334155" strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} interval="preserveStartEnd" />
              <YAxis yAxisId="left" domain={[0, 100]} tick={{ fontSize: 10 }} />
              <YAxis yAxisId="right" orientation="right" tick={{ fontSize: 10 }} />
              <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid #475569", borderRadius: 8 }} />
              <Legend />
              <Line yAxisId="left" type="monotone" dataKey="prob" stroke="#60a5fa" name="P(stress) %" strokeWidth={2} dot={false} />
              <Line yAxisId="right" type="monotone" dataKey="vxn" stroke="#f97316" name="VXN" dot={false} />
              <Line yAxisId="right" type="monotone" dataKey="vix" stroke="#a78bfa" name="VIX" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
