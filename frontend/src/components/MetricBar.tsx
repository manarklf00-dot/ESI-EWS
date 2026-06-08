type Props = {
  label: string;
  value: number;
  description: string;
  color: string;
};

export function MetricBar({ label, value, description, color }: Props) {
  // z-scores typically -3 to +3; map to 0-100%
  const pct = Math.min(100, Math.max(0, ((value + 3) / 6) * 100));
  const display = value >= 0 ? `+${value.toFixed(2)}` : value.toFixed(2);

  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between text-sm">
        <span className="font-medium text-slate-200">{label}</span>
        <span className="font-mono text-slate-400">{display}</span>
      </div>
      <div className="h-2 overflow-hidden rounded-full bg-slate-800">
        <div className="h-full rounded-full transition-all" style={{ width: `${pct}%`, backgroundColor: color }} />
      </div>
      {description && <p className="text-xs text-slate-600">{description}</p>}
    </div>
  );
}
