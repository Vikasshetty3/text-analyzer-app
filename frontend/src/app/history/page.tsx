"use client";

import { useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { HistoryList } from "@/components/HistoryList";
import { EmptyState, LoadingState } from "@/components/StateViews";
import { useAuth } from "@/lib/auth";

export default function HistoryPage() {
  const router = useRouter();
  const { user, isLoading } = useAuth();

  useEffect(() => {
    if (!isLoading && !user) {
      router.replace("/login");
    }
  }, [isLoading, user, router]);

  if (isLoading) {
    return <LoadingState message="Verifying your session..." />;
  }

  if (!user) {
    return (
      <EmptyState
        title="Authentication required"
        description="Please log in to view your past text analyses."
        actionHref="/login"
        actionLabel="Go to login"
      />
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Submission History
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Review your past 10-text submissions and their 100-word Gemini analyses.
          </p>
        </div>
        <Link
          href="/analyze"
          className="rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
        >
          New Analysis
        </Link>
      </div>

      <HistoryList />
    </div>
  );
}
