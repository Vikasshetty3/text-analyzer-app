"use client";

import Link from "next/link";
import { useAuth } from "@/lib/auth";

export default function HomePage() {
  const { user, isLoading } = useAuth();

  return (
    <div className="space-y-10 py-6">
      <section className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm sm:p-12">
        <span className="inline-flex items-center rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
          FastAPI · PostgreSQL · Google Gemini 1.5 Flash
        </span>
        <h1 className="mt-4 text-3xl font-extrabold tracking-tight text-slate-900 sm:text-4xl">
          Synthesize 10 Texts Into One Crisp 100-Word Analysis
        </h1>
        <p className="mt-4 max-w-2xl text-base leading-relaxed text-slate-600">
          Submit ten passages of 150–250 words each with live word-count validation. Our
          backend combines them into a single prompt for Gemini 1.5 Flash, enforces a strict
          100-word cap in code, and saves every analysis to your personal history.
        </p>

        <div className="mt-8 flex flex-wrap gap-3">
          {!isLoading && user ? (
            <>
              <Link
                href="/analyze"
                className="rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
              >
                Open Text Analyzer
              </Link>
              <Link
                href="/history"
                className="rounded-xl border border-slate-300 bg-white px-5 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-50"
              >
                View Submission History
              </Link>
            </>
          ) : (
            <>
              <Link
                href="/signup"
                className="rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
              >
                Get Started
              </Link>
              <Link
                href="/login"
                className="rounded-xl border border-slate-300 bg-white px-5 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-50"
              >
                Log in
              </Link>
            </>
          )}
        </div>
      </section>

      <section className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <h2 className="text-sm font-bold text-slate-900">1. Live Word Validation</h2>
          <p className="mt-1.5 text-sm text-slate-600">
            Real-time word counters and inline validation on all 10 text boxes before submission,
            mirrored server-side.
          </p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <h2 className="text-sm font-bold text-slate-900">2. Strict 100-Word Cap</h2>
          <p className="mt-1.5 text-sm text-slate-600">
            Gemini returns themes, tone, and takeaways; backend code retries and truncates if the
            output exceeds 100 words.
          </p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <h2 className="text-sm font-bold text-slate-900">3. Paginated History</h2>
          <p className="mt-1.5 text-sm text-slate-600">
            Every submission and its 10 source texts are stored in PostgreSQL and accessible in your
            JWT-protected history.
          </p>
        </div>
      </section>
    </div>
  );
}
