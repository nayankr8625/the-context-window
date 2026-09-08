import type { ArchiveDetail, ArchiveSummary, MetaResponse, PipelineStatus } from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    cache: init?.method && init.method !== "GET" ? "no-store" : init?.cache,
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function getApiUrl() {
  return API_URL;
}

export async function getMeta(): Promise<MetaResponse | null> {
  try {
    return await request<MetaResponse>("/api/v1/meta", { next: { revalidate: 30 } });
  } catch {
    return null;
  }
}

export async function getArchives(query?: string): Promise<ArchiveSummary[]> {
  try {
    const suffix = query ? `?q=${encodeURIComponent(query)}` : "";
    return await request<ArchiveSummary[]>(`/api/v1/archives${suffix}`, { next: { revalidate: 30 } });
  } catch {
    return [];
  }
}

export async function getArchive(edition: number): Promise<ArchiveDetail | null> {
  try {
    return await request<ArchiveDetail>(`/api/v1/archives/${edition}`, { next: { revalidate: 15 } });
  } catch {
    return null;
  }
}

export async function subscribe(email: string) {
  return request<{ message: string; email: string }>("/api/v1/subscribers", {
    method: "POST",
    body: JSON.stringify({ email }),
  });
}

export async function unsubscribe(token: string) {
  return request<{ status: string }>("/api/v1/subscribers/unsubscribe", {
    method: "POST",
    body: JSON.stringify({ token }),
  });
}

export async function runPipeline(weekFocus: string, dryRun: boolean) {
  return request<{ run_id: string; status: string }>("/api/v1/pipeline/run", {
    method: "POST",
    body: JSON.stringify({ week_focus: weekFocus, dry_run: dryRun, skip_distribution: dryRun }),
  });
}

export async function getPipelineStatus(runId: string): Promise<PipelineStatus> {
  return request<PipelineStatus>(`/api/v1/pipeline/status/${runId}`, { cache: "no-store" });
}

export async function getPipelineRuns() {
  try {
    return await request<Array<Record<string, unknown>>>("/api/v1/pipeline/runs", { cache: "no-store" });
  } catch {
    return [];
  }
}

export async function getSubscribers() {
  try {
    return await request<Array<{ id: string; email: string; status: string; joined_at?: string }>>(
      "/api/v1/subscribers",
      { cache: "no-store" }
    );
  } catch {
    return [];
  }
}

export async function getMetrics() {
  try {
    return await request<{
      subscribers: number;
      editions: number;
      campaigns: Array<Record<string, unknown>>;
      runs: Array<Record<string, unknown>>;
    }>("/api/v1/metrics", { cache: "no-store" });
  } catch {
    return { subscribers: 0, editions: 0, campaigns: [], runs: [] };
  }
}
