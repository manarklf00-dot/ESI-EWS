import { PageHeader } from "@/components/PageHeader";

export default function GuidePage() {
  return (
    <div className="space-y-8">
      <PageHeader title="About" subtitle="ESI-EWS methodology" />

      <div className="card text-sm leading-relaxed text-slate-300">
        <p>
          ESI-EWS estimates the probability of a systemic stress event within a 13-week horizon. The
          model combines expectation synchronization across market participants with institutional
          crowding to produce a forward-looking risk forecast.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {[
          { page: "Forecast", desc: "Current P(stress) and alert status" },
          { page: "Agents", desc: "Analyst, institutional, retail sync layers" },
          { page: "Validation", desc: "Out-of-sample model performance" },
          { page: "History", desc: "Weekly probability time series" },
          { page: "Alerts", desc: "Elevated and high-risk events" },
        ].map((item) => (
          <div key={item.page} className="card">
            <p className="text-lg font-semibold text-white">{item.page}</p>
            <p className="mt-1 text-sm text-slate-400">{item.desc}</p>
          </div>
        ))}
      </div>

      <div className="card">
        <h2 className="section-title mb-4">Model</h2>
        <table className="w-full text-left text-sm">
          <tbody className="text-slate-300">
            <tr className="border-b border-slate-800">
              <td className="py-3 font-medium">ESI</td>
              <td className="py-3">PCA of three agent synchronization layers</td>
            </tr>
            <tr className="border-b border-slate-800">
              <td className="py-3 font-medium">Crowding</td>
              <td className="py-3">Sector institutional ownership (SEC 13F IOp)</td>
            </tr>
            <tr>
              <td className="py-3 font-medium">Interaction</td>
              <td className="py-3">ESI × Crowding</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div className="card text-sm text-slate-400">
        <p>Data: DoltHub EPS dispersion, yfinance upgrades, SEC 13F IOp, ETF.com flows, CBOE retail sentiment</p>
        <p className="mt-2">Estimator: Probit · Train ≤2022 · Test 2023+</p>
      </div>
    </div>
  );
}
