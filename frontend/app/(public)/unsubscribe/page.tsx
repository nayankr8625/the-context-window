"use client";

import { FormEvent, Suspense, useState } from "react";
import { useSearchParams } from "next/navigation";
import { unsubscribe } from "@/lib/api";

function UnsubscribeForm() {
  const params = useSearchParams();
  const [token, setToken] = useState(params.get("token") ?? "");
  const [status, setStatus] = useState("");

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    try {
      const result = await unsubscribe(token);
      setStatus(result.status === "unsubscribed" ? "You have left the Sunday list." : result.status);
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Token not found.");
    }
  }

  return (
    <form onSubmit={onSubmit} className="mt-8 max-w-md space-y-4">
      <input
        value={token}
        onChange={(e) => setToken(e.target.value)}
        placeholder="Paste your unsubscribe token"
        className="w-full rounded-full border border-white/10 bg-black/40 px-5 py-3 text-white outline-none"
      />
      <button className="rounded-full bg-white px-5 py-3 text-sm font-medium text-ink">Leave the list</button>
      {status && <p className="text-sm text-amber-400">{status}</p>}
    </form>
  );
}

export default function UnsubscribePage() {
  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <h1 className="display text-6xl text-white">If we wasted your window, leave.</h1>
      <p className="mt-4 text-fog">No dark patterns. The desk will take the hint.</p>
      <Suspense>
        <UnsubscribeForm />
      </Suspense>
    </main>
  );
}
