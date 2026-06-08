type Props = { probability: number; alertLevel: string };

export function RiskGauge({ probability, alertLevel }: Props) {
  const pct = Math.round(probability * 100);

  const color =
    alertLevel === "high"
      ? "#ef4444"
      : alertLevel === "elevated"
        ? "#f97316"
        : alertLevel === "watch"
          ? "#eab308"
          : "#22c55e";

  return (
    <div className="flex flex-col items-center">
      <div className="relative h-36 w-72">
        <svg viewBox="0 0 200 110" className="h-full w-full">
          <path d="M 20 100 A 80 80 0 0 1 180 100" fill="none" stroke="#334155" strokeWidth="14" strokeLinecap="round" />
          <path
            d="M 20 100 A 80 80 0 0 1 180 100"
            fill="none"
            stroke={color}
            strokeWidth="14"
            strokeLinecap="round"
            strokeDasharray={`${probability * 251} 251`}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-end pb-2">
          <span className="text-5xl font-bold" style={{ color }}>
            {pct}%
          </span>
          <span className="text-xs text-slate-500">P(stress)</span>
        </div>
      </div>
    </div>
  );
}
