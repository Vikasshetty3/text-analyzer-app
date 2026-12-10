"use client";

import React, { useState } from "react";
import { Submission } from "@/lib/api";
import { MAX_ANALYSIS_WORDS, countWords } from "@/lib/wordCount";

export function AnalysisResult({ submission }: { submission: Submission }) {
  const [showTexts, setShowTexts] = useState(false);
  const formattedDate = new Date(submission.created_at).toLocaleString();

  return (
    <section
      aria-label="Analysis Result"
      className="rounded-2xl border border-indigo-200 bg-gradient-to-br from-indigo-50 via-white to-slate-50 p-6 shadow-sm"
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <span className="inline-flex items-center rounded-full bg-indigo-100 px-2.5 py-0.5 text-xs font-semibold text-indigo-800">
            Submission #{submission.id}
          </span>
          <h2 className="mt-2 text-lg font-bold text-slate-900">
            Unified Gemini Analysis
          </h2>
          <p className="text-xs text-slate-500">Generated on {formattedDate}</p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {submission.cached && (
            <span className="rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-800">
              Cached result
            </span>
          )}
          <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-800">
            {submission.analysis_word_count} / {MAX_ANALYSIS_WORDS} words max
          </span>
        </div>
      </div>

      <div className="mt-4 rounded-xl border border-slate-200 bg-white p-4 text-sm leading-relaxed text-slate-800 shadow-xs">
        {submission.analysis}
      </div>

      <div className="mt-4">
        <button
          type="button"
          onClick={() => setShowTexts((prev) => !prev)}
          className="text-xs font-semibold text-indigo-600 hover:text-indigo-800"
        >
          {showTexts ? "Hide submitted 10 texts" : "Inspect submitted 10 texts"}
        </button>

        {showTexts && (
          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            {submission.texts.map((text, index) => (
              <div
                key={index}
                className="rounded-xl border border-slate-200 bg-white p-3 text-xs text-slate-700"
              >
                <div className="mb-1 flex items-center justify-between font-semibold text-slate-900">
                  <span>Text {index + 1}</span>
                  <span className="text-slate-500">{countWords(text)} words</span>
                </div>
                <p className="line-clamp-4 leading-relaxed">{text}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
