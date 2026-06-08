type Props = {
  name: string;
  role: string;
  proxy: string;
  value: number;
  color: string;
  quality?: "fresh" | "partial" | "fallback";
};

const QSTYLE: Record<string, string> = {
  fresh: "text-emerald-400",
  partial: "text-amber-400",
  fallback: "text-orange-400",
};

export function AgentCard({ name, role, proxy, value, color, quality }: Props) {
  const level = value > 0.5 ? "High sync" : value < -0.5 ? "Low sync" : "Neutral";
  const levelColor = value > 0.5 ? "text-orange-300" : value < -0.5 ? "text-emerald-300" : "text-slate-400";

  return (
    <div className="card border-l-4" style={{ borderLeftColor: color }}>
      <p className="label">{name}</p>
      <p className="mt-1 text-sm text-slate-300">{role}</p>
      <p className="mt-3 font-mono text-3xl font-bold text-white">
        {value >= 0 ? "+" : ""}
        {value.toFixed(2)}
      </p>
      <p className={`mt-1 text-sm font-medium ${levelColor}`}>{level}</p>
      <p className="mt-3 text-xs text-slate-600">{proxy}</p>
      {quality && (
        <p className={`mt-1 text-[10px] uppercase tracking-wide ${QSTYLE[quality]}`}>
          Data: {quality}
        </p>
      )}
    </div>
  );
}
