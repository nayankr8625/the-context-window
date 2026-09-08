"use client";

import { useEffect, useMemo, useState } from "react";
import { PipelineBoard } from "@/components/PipelineBoard";
import { getApiUrl, getMeta, getMetrics, getPipelineRuns, getPipelineStatus, runPipeline } from "@/lib/api";
import type { MetaResponse, PipelineEvent, PipelineStatus } from "@/lib/types";

export default function DashboardPage() {
  const [weekFocus, setWeekFocus] = useState("");
  const [dryRun, setDryRun] = useState(true);
  const [runId, setRunId] = useState<string | null>(null);
  const [status, setStatus] = useState<PipelineStatus | null>(null);
  const [meta, setMeta] = useState<MetaResponse | null>(null);
  const [metrics, setMetrics] = useState<Awaited<ReturnType<typeof getMetrics>> | null>(null);
  const [runs, setRuns] = useState<Array<Record<string, unknown>>>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    void Promise.all([getMeta(), getMetrics(), getPipelineRuns()]).then(([m, met, r]) => {
      setMeta(m);
      setMetrics(met);
      setRuns(r);
    });
  }, []);

  useEffect(() => {
    if (!runId) return;
    const timer = setInterval(async () => {
      try {
        const next = await getPipelineStatus(runId);
        setStatus(next);
        if (next.status === "completed" || next.status === "failed") {
          clearInterval(timer);
          setLoading(false);
          setRuns(await getPipelineRuns());
          setMetrics(await getMetrics());
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : "Status failed");
        clearInterval(timer);
        setLoading(false);
      }
    }, 2500);
    return () => clearInterval(timer);
  }, [runId]);

  const activeNode = useMemo(() => {
    const events = status?.events ?? [];
    const last = [...events].reverse().find((event) => event.node !== "system");
    return last?.node;
  }, [status]);

  async function trigger() {
    setLoading(true);
    setError("");
    setStatus(null);
    try {
      const result = await runPipeline(weekFocus, dryRun);
      setRunId(result.run_id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not start the desk");
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto max-w-6xl px-6 py-14">
      <div className="flex flex-wrap items-end justify-between gap-6">
        <div>
          <p className="mono text-xs uppercase tracking-[0.28em] text-amber-500">Control room</p>
          <h1 className="display mt-2 text-5xl text-white">Run the Sunday machine.</h1>
        </div>
        <p className="text-sm text-fog">API {getApiUrl()}</p>
      </div>

      <section className="mt-10 grid gap-4 md:grid-cols-4">
        {[
          ["Readers", metrics?.subscribers ?? meta?.subscribers ?? 0],
          ["Editions", metrics?.editions ?? meta?.editions ?? 0],
          ["Store", meta?.storage ?? "local"],
          ["Mode", dryRun ? "dry run" : "live send"],
        ].map(([label, value]) => (
          <div key={String(label)} className="rounded-3xl border border-white/10 bg-black/30 p-5">
            <p className="mono text-[11px] uppercase tracking-[0.2em] text-fog">{label}</p>
            <p className="display mt-2 text-3xl text-white">{value}</p>
          </div>
        ))}
      </section>

      <section className="mt-10 rounded-3xl border border-white/10 bg-paper p-6">
        <label className="text-sm text-fog">Week focus</label>
        <input
          value={weekFocus}
          onChange={(e) => setWeekFocus(e.target.value)}
          placeholder="e.g. Reasoning models and the cost of a good answer"
          className="mt-2 w-full rounded-2xl border border-white/10 bg-black/40 px-4 py-3 text-white outline-none focus:border-violet-500"
        />
        <div className="mt-4 flex flex-wrap gap-2">
          {(meta?.focus_suggestions ?? []).slice(0, 6).map((idea) => (
            <button
              key={idea}
              type="button"
              onClick={() => setWeekFocus(idea)}
              className="rounded-full border border-white/10 px-3 py-1 text-xs text-fog hover:border-violet-500 hover:text-white"
            >
              {idea}
            </button>
          ))}
        </div>
        <label className="mt-6 flex items-center gap-3 text-sm text-fog">
          <input type="checkbox" checked={dryRun} onChange={(e) => setDryRun(e.target.checked)} />
          Dry run — file the edition, skip the live send
        </label>
        <button
          onClick={trigger}
          disabled={loading || weekFocus.trim().length < 2}
          className="mt-6 rounded-full bg-violet-500 px-6 py-3 text-sm font-semibold text-white disabled:opacity-40"
        >
          {loading ? "Desk is open…" : "Run pipeline"}
        </button>
        {error && <p className="mt-4 text-sm text-amber-400">{error}</p>}
      </section>

      <section className="mt-10">
        <PipelineBoard activeNode={activeNode} status={status?.status} />
        {status && (
          <div className="mt-6 rounded-3xl border border-white/10 bg-black/30 p-5">
            <div className="flex items-center justify-between">
              <p className="mono text-xs uppercase tracking-[0.2em] text-violet-400">{status.status}</p>
              <p className="text-xs text-fog">{status.run_id}</p>
            </div>
            <ol className="mt-4 max-h-72 space-y-2 overflow-auto text-sm">
              {(status.events as PipelineEvent[]).map((event, index) => (
                <li key={`${event.ts}-${index}`} className="grid grid-cols-[110px_1fr] gap-3 text-fog">
                  <span className="mono text-violet-300">{event.node}</span>
                  <span>{event.message}</span>
                </li>
              ))}
            </ol>
            {status.result && (
              <pre className="mt-4 overflow-auto rounded-2xl bg-ink p-4 text-xs text-fog">
                {JSON.stringify(status.result, null, 2)}
              </pre>
            )}
          </div>
        )}
      </section>

      <section className="mt-12">
        <h2 className="display text-3xl text-white">Recent runs</h2>
        <div className="mt-4 divide-y divide-white/5 rounded-3xl border border-white/10">
          {runs.length === 0 && <p className="p-5 text-sm text-fog">No runs yet.</p>}
          {runs.map((run) => (
            <div key={String(run.id)} className="flex flex-wrap items-center justify-between gap-3 px-5 py-4 text-sm">
              <span className="text-white">{String(run.week_focus ?? "Untitled")}</span>
              <span className="mono text-fog">{String(run.status)}</span>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
