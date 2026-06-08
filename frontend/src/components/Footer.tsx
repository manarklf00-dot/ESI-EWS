export function Footer() {
  return (
    <footer className="mt-16 border-t border-slate-800 px-6 py-8">
      <div className="mx-auto flex max-w-6xl flex-col gap-4 text-xs text-slate-500 md:flex-row md:justify-between">
        <div>
          <p className="font-medium text-slate-400">ESI-EWS · Systemic Risk Early Warning</p>
          <p className="mt-1">DoltHub · SEC 13F · CBOE · ETF flows</p>
        </div>
        <div className="text-right">
          <p>Stress: VXN spike or 8% drawdown within 13 weeks</p>
          <p className="mt-1">Probit(ESI + Crowding + Interaction)</p>
        </div>
      </div>
    </footer>
  );
}
