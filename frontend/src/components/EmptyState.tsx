import React from "react";
import { type LucideIcon } from "lucide-react";

interface EmptyStateProps {
  icon: LucideIcon;
  title: string;
  description: string;
  actionLabel?: string;
  onAction?: () => void;
}

export function EmptyState({
  icon: Icon,
  title,
  description,
  actionLabel,
  onAction,
}: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center min-h-[40vh] gap-4 px-6 text-center">
      <div className="flex h-16 w-16 items-center justify-center rounded-full bg-slate-100">
        <Icon className="h-8 w-8 text-slate-400" />
      </div>

      <h2 className="text-lg font-semibold text-[#102a43]">{title}</h2>

      <p className="max-w-sm text-sm text-slate-500">{description}</p>

      {actionLabel && onAction && (
        <button
          onClick={onAction}
          className="mt-2 min-h-[48px] rounded-xl bg-emerald-500 px-8 py-3 text-base font-semibold text-white shadow-sm active:scale-95 transition-transform"
        >
          {actionLabel}
        </button>
      )}
    </div>
  );
}
