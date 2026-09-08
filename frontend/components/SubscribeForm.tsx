"use client";

import { FormEvent, useState } from "react";
import { subscribe } from "@/lib/api";

export function SubscribeForm({ size = "lg" }: { size?: "lg" | "sm" }) {
  const [email, setEmail] = useState("");
  const [status, setStatus] = useState<"idle" | "loading" | "ok" | "err">("idle");
  const [message, setMessage] = useState("");

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setStatus("loading");
    try {
      const result = await subscribe(email);
      setStatus("ok");
      setMessage(result.message);
      setEmail("");
    } catch (error) {
      setStatus("err");
      setMessage(error instanceof Error ? error.message : "Could not subscribe.");
    }
  }

  return (
    <form onSubmit={onSubmit} className={size === "lg" ? "w-full max-w-xl" : "w-full"}>
      <div className="flex flex-col gap-3 sm:flex-row">
        <input
          type="email"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="you@domain.com"
          className="flex-1 rounded-full border border-white/10 bg-black/40 px-5 py-3 text-white outline-none placeholder:text-fog focus:border-violet-500"
        />
        <button
          type="submit"
          disabled={status === "loading"}
          className="rounded-full bg-violet-500 px-6 py-3 text-sm font-semibold text-white transition hover:bg-violet-600 disabled:opacity-50"
        >
          {status === "loading" ? "Filing…" : "Take the Sunday seat"}
        </button>
      </div>
      {message && (
        <p className={`mt-3 text-sm ${status === "ok" ? "text-mint-500" : "text-amber-400"}`}>
          {message}
        </p>
      )}
    </form>
  );
}
