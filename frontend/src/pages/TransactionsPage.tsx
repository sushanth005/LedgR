import React, { useState, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { Receipt, Filter, Mic, ChevronDown } from "lucide-react";
import { api } from "@/api";
import { useApi } from "@/hooks/useApi";
import {
  formatPaiseShort,
  formatDateTime,
  kindLabel,
  kindColor,
} from "@/lib/utils";
import type { Paginated, Receipt as ReceiptType } from "@/types";
import { LoadingSpinner } from "@/components/LoadingSpinner";
import { ErrorState } from "@/components/ErrorState";
import { EmptyState } from "@/components/EmptyState";

/* ------------------------------------------------------------------ */
/*  Filter chips                                                       */
/* ------------------------------------------------------------------ */

type KindFilter = "all" | "sale" | "repayment" | "expense";

const FILTERS: { key: KindFilter; label: string }[] = [
  { key: "all", label: "All" },
  { key: "sale", label: "Sales" },
  { key: "repayment", label: "Repayments" },
  { key: "expense", label: "Expenses" },
];

/* ------------------------------------------------------------------ */
/*  Skeleton card                                                      */
/* ------------------------------------------------------------------ */

function SkeletonCard() {
  return (
    <div className="rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-100 animate-pulse">
      <div className="flex items-center justify-between">
        <div className="h-5 w-16 rounded bg-slate-200" />
        <div className="h-5 w-20 rounded bg-slate-200" />
      </div>
      <div className="mt-3 flex items-center justify-between">
        <div className="h-4 w-28 rounded bg-slate-200" />
        <div className="h-4 w-16 rounded bg-slate-200" />
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/*  Transaction card                                                   */
/* ------------------------------------------------------------------ */

interface TxCardProps {
  tx: ReceiptType;
  onClick: () => void;
}

function TransactionCard({ tx, onClick }: TxCardProps) {
  const cashPayment = tx.payments.find((p) => p.method === "cash");
  const upiPayment = tx.payments.find((p) => p.method === "upi");

  return (
    <button
      type="button"
      onClick={onClick}
      className="w-full rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-100 text-left active:scale-[0.98] transition-transform min-h-[48px]"
    >
      {/* Top row: kind badge + total */}
      <div className="flex items-center justify-between gap-2">
        <span
          className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ${kindColor(tx.kind)}`}
        >
          {kindLabel(tx.kind)}
        </span>
        <span className="text-lg font-bold text-[#102a43]">
          {formatPaiseShort(tx.total_paise)}
        </span>
      </div>

      {/* Payment breakdown */}
      <div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-slate-500">
        {cashPayment && (
          <span>Cash {formatPaiseShort(cashPayment.amount_paise)}</span>
        )}
        {upiPayment && (
          <span>UPI {formatPaiseShort(upiPayment.amount_paise)}</span>
        )}
        {tx.credit_paise > 0 && (
          <span className="text-amber-600 font-medium">
            Credit {formatPaiseShort(tx.credit_paise)}
          </span>
        )}
      </div>

      {/* Bottom row: customer + time */}
      <div className="mt-2 flex items-center justify-between text-xs text-slate-400">
        {tx.customer_id ? (
          <span className="truncate max-w-[50%]">
            Customer: {tx.customer_id.slice(0, 8)}…
          </span>
        ) : (
          <span>Walk-in</span>
        )}
        <span>{formatDateTime(tx.occurred_at)}</span>
      </div>
    </button>
  );
}

/* ------------------------------------------------------------------ */
/*  TransactionsPage                                                   */
/* ------------------------------------------------------------------ */

export function TransactionsPage() {
  const navigate = useNavigate();
  const [filter, setFilter] = useState<KindFilter>("all");
  const [allItems, setAllItems] = useState<ReceiptType[]>([]);
  const [cursor, setCursor] = useState<string | null>(null);
  const [loadingMore, setLoadingMore] = useState(false);

  // Build fetch params from filter
  const fetchParams = filter === "all" ? {} : { method: filter };

  const { data, loading, error, refetch } = useApi(
    () => api.getTransactions(fetchParams),
    [filter],
  );

  // Sync initial page data into allItems
  React.useEffect(() => {
    if (data) {
      setAllItems(data.items);
      setCursor(data.next_cursor);
    }
  }, [data]);

  // Handle filter change
  const handleFilterChange = useCallback(
    (key: KindFilter) => {
      setFilter(key);
      setAllItems([]);
      setCursor(null);
    },
    [],
  );

  // Load more
  const loadMore = useCallback(async () => {
    if (!cursor || loadingMore) return;
    setLoadingMore(true);
    try {
      const page = await api.getTransactions({ ...fetchParams, cursor });
      setAllItems((prev) => [...prev, ...page.items]);
      setCursor(page.next_cursor);
    } catch {
      // silently fail – user can retry
    } finally {
      setLoadingMore(false);
    }
  }, [cursor, loadingMore, fetchParams]);

  /* ---- Error ---- */
  if (error) {
    return <ErrorState message={error} onRetry={refetch} />;
  }

  return (
    <div className="min-h-screen bg-slate-50 pb-24">
      {/* Header */}
      <header className="bg-gradient-to-r from-[#102a43] to-[#243b53] px-5 pb-5 pt-6">
        <h1 className="text-xl font-bold text-white">Transaction History</h1>
      </header>

      <main className="mx-auto max-w-lg px-4 -mt-2 space-y-4">
        {/* Filter chips */}
        <div className="flex gap-2 overflow-x-auto py-2 no-scrollbar">
          {FILTERS.map(({ key, label }) => (
            <button
              key={key}
              type="button"
              onClick={() => handleFilterChange(key)}
              className={`min-h-[40px] whitespace-nowrap rounded-full px-4 py-2 text-sm font-medium transition-colors ${
                filter === key
                  ? "bg-emerald-500 text-white shadow-sm"
                  : "bg-white text-slate-600 ring-1 ring-slate-200"
              }`}
            >
              {label}
            </button>
          ))}
        </div>

        {/* Loading skeleton */}
        {loading && (
          <div className="space-y-3">
            <SkeletonCard />
            <SkeletonCard />
            <SkeletonCard />
            <SkeletonCard />
          </div>
        )}

        {/* Empty state */}
        {!loading && allItems.length === 0 && (
          <EmptyState
            icon={Mic}
            title="No transactions yet"
            description="Use the voice copilot to record your first sale!"
            actionLabel="Record Sale"
            onAction={() => navigate("/voice")}
          />
        )}

        {/* Transaction list */}
        {!loading && allItems.length > 0 && (
          <div className="space-y-3">
            {allItems.map((tx) => (
              <TransactionCard
                key={tx.transaction_id}
                tx={tx}
                onClick={() => navigate(`/transactions/${tx.transaction_id}`)}
              />
            ))}

            {/* Load more */}
            {cursor && (
              <button
                type="button"
                onClick={loadMore}
                disabled={loadingMore}
                className="flex min-h-[48px] w-full items-center justify-center gap-2 rounded-xl bg-white px-4 py-3 text-sm font-semibold text-[#102a43] ring-1 ring-slate-200 active:scale-[0.98] transition-transform disabled:opacity-50"
              >
                {loadingMore ? (
                  <div className="h-5 w-5 animate-spin rounded-full border-2 border-slate-300 border-t-[#102a43]" />
                ) : (
                  <>
                    <ChevronDown className="h-4 w-4" />
                    Load More
                  </>
                )}
              </button>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
