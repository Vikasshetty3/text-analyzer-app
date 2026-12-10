"use client";

import React, { useMemo, useState } from "react";
import { ApiError, Submission, createSubmission } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import {
  MAX_WORDS,
  MIN_WORDS,
  REQUIRED_TEXT_COUNT,
  countWords,
  generateSampleTexts,
  getWordCountStatus,
} from "@/lib/wordCount";

interface SubmissionFormProps {
  onSuccess: (submission: Submission) => void;
}

export function SubmissionForm({ onSuccess }: SubmissionFormProps) {
  const { token, clearSession } = useAuth();
  const [texts, setTexts] = useState<string[]>(() =>
    Array.from({ length: REQUIRED_TEXT_COUNT }, () => "")
  );
  const [touched, setTouched] = useState<boolean[]>(() =>
    Array.from({ length: REQUIRED_TEXT_COUNT }, () => false)
  );
  const [attemptedSubmit, setAttemptedSubmit] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const stats = useMemo(() => {
    const counts = texts.map(countWords);
    const statuses = counts.map(getWordCountStatus);
    const validCount = statuses.filter((s) => s.status === "valid").length;
    const allValid = validCount === REQUIRED_TEXT_COUNT;
    return { counts, statuses, validCount, allValid };
  }, [texts]);

  const handleTextChange = (index: number, value: string) => {
    setTexts((prev) => {
      const next = [...prev];
      next[index] = value;
      return next;
    });
  };

  const handleBlur = (index: number) => {
    setTouched((prev) => {
      if (prev[index]) return prev;
      const next = [...prev];
      next[index] = true;
      return next;
    });
  };

  const handleFillSample = () => {
    setTexts(generateSampleTexts());
    setTouched(Array.from({ length: REQUIRED_TEXT_COUNT }, () => true));
    setSubmitError(null);
  };

  const handleClearAll = () => {
    setTexts(Array.from({ length: REQUIRED_TEXT_COUNT }, () => ""));
    setTouched(Array.from({ length: REQUIRED_TEXT_COUNT }, () => false));
    setAttemptedSubmit(false);
    setSubmitError(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setAttemptedSubmit(true);
    setSubmitError(null);

    if (!stats.allValid) {
      setSubmitError(
        `All ${REQUIRED_TEXT_COUNT} text boxes must contain between ${MIN_WORDS} and ${MAX_WORDS} words before submitting.`
      );
      return;
    }

    if (!token) {
      setSubmitError("Your session has expired. Please log in again.");
      return;
    }

    setIsSubmitting(true);
    try {
      const result = await createSubmission(token, texts);
      onSuccess(result);
    } catch (err) {
      if (err instanceof ApiError) {
        if (err.status === 401) {
          clearSession();
          setSubmitError("Your session expired. Please log in again.");
        } else {
          setSubmitError(err.message);
        }
      } else {
        setSubmitError("Failed to submit texts for analysis. Please try again.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const badgeClass = (status: string) => {
    switch (status) {
      case "valid":
        return "bg-emerald-100 text-emerald-800 border-emerald-200";
      case "too_long":
        return "bg-rose-100 text-rose-800 border-rose-200";
      case "too_short":
        return "bg-amber-100 text-amber-800 border-amber-200";
      default:
        return "bg-slate-100 text-slate-600 border-slate-200";
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-xl font-bold text-slate-900">
              Submit 10 Texts for AI Analysis
            </h1>
            <p className="mt-1 text-sm text-slate-600">
              Enter {MIN_WORDS}–{MAX_WORDS} words in each of the {REQUIRED_TEXT_COUNT} boxes.
              Gemini synthesizes all 10 into one 100-word analysis.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={handleFillSample}
              disabled={isSubmitting}
              className="rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 transition hover:bg-indigo-100 disabled:opacity-50"
            >
              Fill sample texts
            </button>
            <button
              type="button"
              onClick={handleClearAll}
              disabled={isSubmitting}
              className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-600 transition hover:bg-slate-100 disabled:opacity-50"
            >
              Clear all
            </button>
          </div>
        </div>

        <div className="mt-4">
          <div className="flex items-center justify-between text-xs font-medium text-slate-600">
            <span>
              Validation progress: {stats.validCount} of {REQUIRED_TEXT_COUNT} boxes ready
            </span>
            <span>{Math.round((stats.validCount / REQUIRED_TEXT_COUNT) * 100)}%</span>
          </div>
          <div className="mt-1.5 h-2 w-full overflow-hidden rounded-full bg-slate-100">
            <div
              className={`h-full transition-all duration-300 ${
                stats.allValid ? "bg-emerald-500" : "bg-indigo-600"
              }`}
              style={{ width: `${(stats.validCount / REQUIRED_TEXT_COUNT) * 100}%` }}
            />
          </div>
        </div>
      </div>

      {submitError && (
        <div
          role="alert"
          className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700"
        >
          {submitError}
        </div>
      )}

      <div className="grid gap-4 md:grid-cols-2">
        {texts.map((value, idx) => {
          const wordCount = stats.counts[idx];
          const { status, message } = stats.statuses[idx];
          const showInlineError =
            status !== "valid" && (touched[idx] || attemptedSubmit || wordCount > 0);

          const borderClass =
            status === "valid"
              ? "border-emerald-300 focus:border-emerald-500 focus:ring-emerald-200"
              : showInlineError
              ? "border-rose-300 focus:border-rose-500 focus:ring-rose-200"
              : "border-slate-300 focus:border-indigo-500 focus:ring-indigo-200";

          return (
            <div
              key={idx}
              className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm"
            >
              <div className="mb-2 flex items-center justify-between gap-2">
                <label
                  htmlFor={`text-box-${idx + 1}`}
                  className="text-sm font-semibold text-slate-900"
                >
                  Text {idx + 1}
                </label>
                <span
                  className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${badgeClass(
                    status
                  )}`}
                >
                  {wordCount} / {MIN_WORDS}–{MAX_WORDS} words
                </span>
              </div>

              <textarea
                id={`text-box-${idx + 1}`}
                rows={6}
                value={value}
                onChange={(e) => handleTextChange(idx, e.target.value)}
                onBlur={() => handleBlur(idx)}
                disabled={isSubmitting}
                placeholder={`Paste or write ${MIN_WORDS}–${MAX_WORDS} words for Text ${idx + 1}...`}
                className={`block w-full resize-y rounded-xl border p-3 text-sm leading-relaxed text-slate-900 outline-none transition focus:ring-2 disabled:bg-slate-50 ${borderClass}`}
              />

              <p
                className={`mt-1.5 text-xs font-medium ${
                  status === "valid"
                    ? "text-emerald-700"
                    : showInlineError
                    ? "text-rose-600"
                    : "text-slate-500"
                }`}
              >
                {message}
              </p>
            </div>
          );
        })}
      </div>

      <div className="sticky bottom-4 z-20 flex flex-col items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white/95 p-4 shadow-lg backdrop-blur sm:flex-row">
        <p className="text-sm text-slate-600">
          {stats.allValid
            ? "All 10 texts meet the 150–250 word requirement."
            : `${REQUIRED_TEXT_COUNT - stats.validCount} text box(es) still need adjustment.`}
        </p>

        <button
          type="submit"
          disabled={!stats.allValid || isSubmitting}
          className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-6 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300 sm:w-auto"
        >
          {isSubmitting && (
            <span className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
          )}
          {isSubmitting ? "Analyzing with Gemini..." : "Analyze All 10 Texts"}
        </button>
      </div>
    </form>
  );
}
