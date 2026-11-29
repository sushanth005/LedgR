import React from "react";
import { AlertCircle } from "lucide-react";

interface ErrorStateProps {
  message: string;
  onRetry?: () => void;
}

export function ErrorState({ message, onRetry }: ErrorStateProps) {
  return (
    <div className="flex flex-col items-center justify-center min-h-[60vh] gap-4 px-6 text-center">
      <div className="flex h-16 w-16 items-center justify-center rounded-full bg-red-100">
        <AlertCircle className="h-8 w-8 text-red-500" />
      </div>

      <h2 className="text-lg font-semibold text-[#102a43]">
        Something went wrong
      </h2>

      <p className="max-w-sm text-sm text-slate-500">{message}</p>

      {onRetry && (
        <button
          onClick={onRetry}
          className="mt-2 min-h-[48px] rounded-xl bg-emerald-500 px-8 py-3 text-base font-semibold text-white shadow-sm active:scale-95 transition-transform"
        >
          Try Again
        </button>
      )}
    </div>
  );
}
