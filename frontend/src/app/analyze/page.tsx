"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AnalysisResult } from "@/components/AnalysisResult";
import { EmptyState, LoadingState } from "@/components/StateViews";
import { SubmissionForm } from "@/components/SubmissionForm";
import { Submission } from "@/lib/api";
import { useAuth } from "@/lib/auth";

export default function AnalyzePage() {
  const router = useRouter();
  const { user, isLoading } = useAuth();
  const [latestResult, setLatestResult] = useState<Submission | null>(null);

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
        description="Please log in to submit texts for Gemini analysis."
        actionHref="/login"
        actionLabel="Go to login"
      />
    );
  }

  return (
    <div className="space-y-8">
      {latestResult ? (
        <AnalysisResult submission={latestResult} />
      ) : (
        <div className="rounded-2xl border border-slate-200 bg-white px-5 py-4 text-sm text-slate-600 shadow-xs">
          Your unified 100-word max Gemini analysis will appear here once all 10 texts are submitted.
        </div>
      )}

      <SubmissionForm
        onSuccess={(submission) => {
          setLatestResult(submission);
          window.scrollTo({ top: 0, behavior: "smooth" });
        }}
      />
    </div>
  );
}
