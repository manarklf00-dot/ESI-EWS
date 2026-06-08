const STYLES: Record<string, string> = {
  normal: "bg-emerald-500/20 text-emerald-300 border-emerald-500/40",
  watch: "bg-yellow-500/20 text-yellow-300 border-yellow-500/40",
  elevated: "bg-orange-500/20 text-orange-300 border-orange-500/40",
  high: "bg-red-500/20 text-red-300 border-red-500/40",
};

const LABELS: Record<string, string> = {
  normal: "Normal",
  watch: "Watch",
  elevated: "Elevated",
  high: "High Risk",
};

export function AlertBadge({ level }: { level: string }) {
  return (
    <span
      className={`inline-flex items-center rounded-full border px-3 py-1 text-sm font-semibold uppercase tracking-wide ${STYLES[level] ?? STYLES.normal}`}
    >
      {LABELS[level] ?? level}
    </span>
  );
}
