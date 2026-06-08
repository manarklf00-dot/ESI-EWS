type AgentQuality = {
  status: string;
  sources: string;
};

type Props = {
  overall?: string;
  agents?: Record<string, AgentQuality>;
  compact?: boolean;
};

const STYLES: Record<string, string> = {
  fresh: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  partial: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  fallback: "bg-orange-500/15 text-orange-300 border-orange-500/30",
};

const LABELS: Record<string, string> = {
  fresh: "Fresh",
  partial: "Partial",
  fallback: "Fallback",
};

export function DataQualityBadge({ overall, agents, compact }: Props) {
  if (!overall && !agents) return null;

  return (
    <div className="card space-y-3">
      <div className="flex flex-wrap items-center gap-2">
        <p className="label">Data quality</p>
        {overall && (
          <span className={`rounded-full border px-2.5 py-0.5 text-xs font-medium ${STYLES[overall] ?? STYLES.partial}`}>
            {LABELS[overall] ?? overall}
          </span>
        )}
      </div>
      {!compact && agents && (
        <div className="grid gap-2 sm:grid-cols-2">
          {Object.entries(agents).map(([name, a]) => (
            <div key={name} className="rounded-lg border border-slate-800 bg-slate-900/40 px-3 py-2">
              <div className="flex items-center justify-between gap-2">
                <p className="text-sm font-medium capitalize text-slate-200">{name}</p>
                <span className={`rounded border px-2 py-0.5 text-[10px] uppercase tracking-wide ${STYLES[a.status]}`}>
                  {LABELS[a.status]}
                </span>
              </div>
              <p className="mt-1 text-xs text-slate-500">{a.sources}</p>
            </div>
          ))}
        </div>
      )}
      <p className="text-xs text-slate-600">
        Fresh = observed this week · Partial = quarterly carry-forward · Fallback = proxy component
      </p>
    </div>
  );
}
