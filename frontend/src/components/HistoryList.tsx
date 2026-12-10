"use client";

import React, { useEffect, useState } from "react";
import { ApiError, PaginatedSubmissions, listSubmissions } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { EmptyState, ErrorState, LoadingState } from "@/components/StateViews";
import { MAX_ANALYSIS_WORDS, countWords } from "@/lib/wordCount";

const PAGE_SIZE = 5;

export function HistoryList() {
  const { token, clearSession } = useAuth();
  const [page, setPage] = useState(1);
  const [refreshKey, setRefreshKey] = useState(0);
  const [data, setData] = useState<PaginatedSubmissions | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [expandedId, setExpandedId] = useState<number | null>(null);

  useEffect(() => {
    if (!token) return;
    let active = true;

    const load = async () => {
      try {
        const res = await listSubmissions(token, page, PAGE_SIZE);
        if (!active) return;
        setData(res);
        setError(null);
      } catch (err) {
        if (!active) return;
        if (err instanceof ApiError && err.status === 401) {
          clearSession();
          setError("Your session expired. Please log in again.");
        } else if (err instanceof ApiError) {
          setError(err.message);
        } else {
          setError("Could not load submission history.");
        }
      } finally {
        if (active) setIsLoading(false);
      }
    };

    void load();

    return () => {
      active = false;
    };
  }, [token, page, refreshKey, clearSession]);

  const handlePageChange = (nextPage: number) => {
    setIsLoading(true);
    setError(null);
    setPage(nextPage);
  };

  const handleRetry = () => {
    setIsLoading(true);
    setError(null);
    setRefreshKey((k) => k + 1);
  };

  if (isLoading) {
    return <LoadingState message="Loading your past analyses..." />;
  }

  if (error) {
    return (
      <ErrorState
        title="Unable to load history"
        message={error}
        onRetry={handleRetry}
      />
    );
  }

  if (!data || data.items.length === 0) {
    return (
      <EmptyState
        title="No submissions yet"
        description="Submit 10 text passages on the Analyze screen to generate your first unified Gemini summary."
        actionHref="/analyze"
        actionLabel="Analyze 10 texts"
      />
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2 text-sm text-slate-600">
        <span>
          Showing <strong className="text-slate-900">{data.items.length}</strong> of{" "}
          <strong className="text-slate-900">{data.total}</strong> total submissions
        </span>
        <span>
          Page <strong className="text-slate-900">{data.page}</strong> of{" "}
          <strong className="text-slate-900">{Math.max(1, data.total_pages)}</strong>
        </span>
      </div>

      <div className="space-y-4">
        {data.items.map((item) => {
          const isExpanded = expandedId === item.id;
          return (
            <article
              key={item.id}
              className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2.5">
                  <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-xs font-semibold text-indigo-700">
                    #{item.id}
                  </span>
                  <time
                    dateTime={item.created_at}
                    className="text-xs font-medium text-slate-500"
                  >
                    {new Date(item.created_at).toLocaleString()}
                  </time>
                </div>

                <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-700">
                  {item.analysis_word_count} / {MAX_ANALYSIS_WORDS} words
                </span>
              </div>

              <p className="mt-3 text-sm leading-relaxed text-slate-800">{item.analysis}</p>

              <div className="mt-3 flex items-center justify-between border-t border-slate-100 pt-3">
                <span className="text-xs text-slate-500">
                  {item.texts.length} submitted passages
                </span>
                <button
                  type="button"
                  onClick={() => setExpandedId(isExpanded ? null : item.id)}
                  className="text-xs font-semibold text-indigo-600 hover:text-indigo-800"
                >
                  {isExpanded ? "Hide source texts" : "View source texts"}
                </button>
              </div>

              {isExpanded && (
                <div className="mt-3 grid gap-2.5 sm:grid-cols-2">
                  {item.texts.map((text, idx) => (
                    <div
                      key={idx}
                      className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-xs text-slate-700"
                    >
                      <div className="mb-1 flex items-center justify-between font-semibold text-slate-900">
                        <span>Text {idx + 1}</span>
                        <span className="text-slate-500">{countWords(text)} words</span>
                      </div>
                      <p className="leading-relaxed">{text}</p>
                    </div>
                  ))}
                </div>
              )}
            </article>
          );
        })}
      </div>

      {data.total_pages > 1 && (
        <div className="flex items-center justify-between pt-2">
          <button
            type="button"
            disabled={page <= 1}
            onClick={() => handlePageChange(Math.max(1, page - 1))}
            className="rounded-xl border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
          >
            Previous
          </button>

          <span className="text-sm text-slate-600">
            Page {data.page} / {data.total_pages}
          </span>

          <button
            type="button"
            disabled={page >= data.total_pages}
            onClick={() => handlePageChange(page + 1)}
            className="rounded-xl border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}
