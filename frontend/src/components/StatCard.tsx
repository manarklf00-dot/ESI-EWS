type Props = {
  label: string;
  value: string;
  description: string;
  accent?: "blue" | "green" | "orange" | "purple";
};

const ACCENT: Record<string, string> = {
  blue: "border-t-blue-500",
  green: "border-t-emerald-500",
  orange: "border-t-orange-500",
  purple: "border-t-purple-500",
};

export function StatCard({ label, value, description, accent = "blue" }: Props) {
  return (
    <div className={`card border-t-4 ${ACCENT[accent]}`}>
      <p className="label">{label}</p>
      <p className="mt-2 text-2xl font-bold text-white">{value}</p>
      <p className="mt-2 text-xs leading-relaxed text-slate-500">{description}</p>
    </div>
  );
}
