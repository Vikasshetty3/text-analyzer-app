"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { AuthForm } from "@/components/AuthForm";
import { LoadingState } from "@/components/StateViews";
import { useAuth } from "@/lib/auth";

export default function SignupPage() {
  const router = useRouter();
  const { user, isLoading } = useAuth();

  useEffect(() => {
    if (!isLoading && user) {
      router.replace("/analyze");
    }
  }, [isLoading, user, router]);

  if (isLoading) {
    return <LoadingState message="Checking session..." />;
  }

  return (
    <div className="py-8">
      <AuthForm mode="signup" />
    </div>
  );
}
