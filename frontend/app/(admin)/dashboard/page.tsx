"use client";

import { useState } from "react";

export default function DashboardPage() {
  const [weekFocus, setWeekFocus] = useState("");
  const [runId, setRunId] = useState<string | null>(null);
  const [status, setStatus] = useState<string | null>(null);
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

  async function triggerRun() {
    setLoading(true);
    setResult(null);
    setStatus("queued");

    const res = await fetch(`${apiUrl}/api/v1/pipeline/run`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ week_focus: weekFocus }),
    });
    const data = await res.json();
    setRunId(data.run_id);

    // Poll for status
    const interval = setInterval(async () => {
      const statusRes = await fetch(`${apiUrl}/api/v1/pipeline/status/${data.run_id}`);
      const statusData = await statusRes.json();
      setStatus(statusData.status);

      if (statusData.status === "completed" || statusData.status === "failed") {
        clearInterval(interval);
        setResult(statusData.result ?? { error: statusData.error });
        setLoading(false);
      }
    }, 10_000);
  }

  return (
    <main className="max-w-2xl mx-auto px-6 py-16">
      <h1 className="text-3xl font-bold text-white mb-2">Pipeline Dashboard</h1>
      <p className="text-gray-400 mb-10">Trigger a manual newsletter run.</p>

      <div className="bg-[#1a1a2e] border border-[#2a2a4a] rounded-xl p-8 space-y-6">
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">Week Focus</label>
          <input
            type="text"
            value={weekFocus}
            onChange={(e) => setWeekFocus(e.target.value)}
            placeholder="e.g. Multimodal AI agents, OpenAI o3..."
            className="w-full bg-[#0f0f1a] border border-[#3a3a5a] rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:border-purple-500"
          />
        </div>

        <button
          onClick={triggerRun}
          disabled={loading || !weekFocus.trim()}
          className="w-full bg-purple-600 hover:bg-purple-700 disabled:opacity-40 disabled:cursor-not-allowed text-white font-semibold py-3 rounded-lg transition-colors"
        >
          {loading ? "Running..." : "Run Pipeline"}
        </button>

        {status && (
          <div className="mt-4">
            <p className="text-sm text-gray-400 mb-1">Status</p>
            <span
              className={`inline-block px-3 py-1 rounded-full text-xs font-bold ${
                status === "completed"
                  ? "bg-green-900 text-green-300"
                  : status === "failed"
                  ? "bg-red-900 text-red-300"
                  : "bg-yellow-900 text-yellow-300"
              }`}
            >
              {status}
            </span>
            {runId && <p className="text-xs text-gray-500 mt-1">Run ID: {runId}</p>}
          </div>
        )}

        {result && (
          <div className="bg-[#0f0f1a] rounded-lg p-4 text-sm font-mono text-gray-300 overflow-auto">
            <pre>{JSON.stringify(result, null, 2)}</pre>
          </div>
        )}
      </div>
    </main>
  );
}
