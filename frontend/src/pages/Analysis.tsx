import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";

type BiasReport = {
  url: string;
  bias_label: string;
  score: number; // -1.0 (Left) to 1.0 (Right)
  justification: string;
};

type AnalysisResponse = {
  keyphrase?: string;
  urls?: string[];
  unbiased_summary?: string;
  individual_reports?: BiasReport[];
  error?: string;
};

const clamp01 = (n: number) => Math.max(0, Math.min(1, n));

function BiasPie({ reports }: { reports: BiasReport[] }) {
  // Aggregate left/center/right based on score buckets
  const { left, center, right } = useMemo(() => {
    let left = 0;
    let center = 0;
    let right = 0;
    for (const r of reports) {
      if (r.score <= -0.2) left += Math.abs(r.score);
      else if (r.score >= 0.2) right += r.score;
      else center += 1; // near-zero scores count as center occurrences
    }
    const total = left + center + right || 1;
    return { left: left / total, center: center / total, right: right / total };
  }, [reports]);

  const leftDeg = Math.round(clamp01(left) * 360);
  const centerDeg = Math.round(clamp01(center) * 360);
  const rightDeg = 360 - leftDeg - centerDeg;

  const gradient = `conic-gradient(#ef4444 0 ${leftDeg}deg, #a3a3a3 ${leftDeg}deg ${
    leftDeg + centerDeg
  }deg, #22c55e ${leftDeg + centerDeg}deg 360deg)`;

  return (
    <div className="flex flex-col items-center gap-3">
      <div
        className="w-40 h-40 rounded-full"
        style={{ background: gradient }}
        aria-label="Bias distribution pie chart"
      />
      <div className="flex gap-4 text-sm text-muted-foreground">
        <span className="inline-flex items-center gap-1">
          <span className="inline-block w-3 h-3 rounded-sm" style={{ background: "#ef4444" }} /> Left
        </span>
        <span className="inline-flex items-center gap-1">
          <span className="inline-block w-3 h-3 rounded-sm" style={{ background: "#a3a3a3" }} /> Center
        </span>
        <span className="inline-flex items-center gap-1">
          <span className="inline-block w-3 h-3 rounded-sm" style={{ background: "#22c55e" }} /> Right
        </span>
      </div>
    </div>
  );
}

export default function Analysis() {
  const [params] = useSearchParams();
  const headline = params.get("headline") || "";

  const [data, setData] = useState<AnalysisResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    async function run() {
      if (!headline) return;
      setLoading(true);
      setError(null);
      try {
        const res = await fetch("/api/analyze", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ headline }),
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const json = (await res.json()) as AnalysisResponse;
        if (!cancelled) setData(json);
      } catch (e: any) {
        if (!cancelled) setError(e?.message || "Failed to analyze");
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    run();
    return () => {
      cancelled = true;
    };
  }, [headline]);

  return (
    <div className="container mx-auto py-10">
      <h1 className="font-display text-3xl font-bold mb-6">Analysis</h1>
      <p className="text-muted-foreground mb-6">{headline}</p>

      {loading && <div>Analyzing…</div>}
      {error && <div className="text-red-500">{error}</div>}

      {!loading && !error && data && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {/* Left: Unbiased Summary */}
          <div className="md:col-span-2 bg-panel rounded-2xl p-6 shadow">
            <h2 className="text-xl font-semibold mb-3">Unbiased Summary</h2>
            <div className="prose max-w-none whitespace-pre-wrap text-panel-foreground">
              {data.unbiased_summary || "No summary generated."}
            </div>
          </div>

          {/* Right: Bias Reports + Pie */}
          <div className="md:col-span-1 bg-panel rounded-2xl p-6 shadow">
            <h2 className="text-xl font-semibold mb-3">Bias Analysis</h2>
            <BiasPie reports={data.individual_reports || []} />

            <div className="mt-6 space-y-4">
              {(data.individual_reports || []).map((r, i) => (
                <div key={i} className="border border-border rounded-xl p-4">
                  <div className="flex justify-between items-start mb-2">
                    <a
                      href={r.url}
                      target="_blank"
                      rel="noreferrer"
                      className="text-accent hover:underline break-all"
                    >
                      Source {i + 1}
                    </a>
                    <span className="text-sm text-muted-foreground">{r.bias_label} ({r.score.toFixed(2)})</span>
                  </div>
                  <p className="text-sm text-muted-foreground">{r.justification}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
