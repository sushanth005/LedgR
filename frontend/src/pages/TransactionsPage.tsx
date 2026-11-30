import { useInterfaceLanguage } from "@/lib/interfaceLanguage";
import React, { useState, useCallback } from "react";
import { Mic, ChevronDown, Package, X, AlertTriangle } from "lucide-react";
import { api } from "@/api";
import { useApi } from "@/hooks/useApi";
import { useWorkspace } from "@/contexts/WorkspaceContext";
import {
  formatPaiseShort,
  formatDateTime,
  formatQuantity,
  kindLabel,
  kindColor,
} from "@/lib/utils";
import type { Receipt as ReceiptType } from "@/types";
import { ErrorState } from "@/components/ErrorState";
import { ReversalCard } from "@/components/voice/ReversalCard";
import { EmptyState } from "@/components/EmptyState";

type MethodFilter = "all" | "cash" | "upi" | "credit";

const FILTERS: { key: MethodFilter; label: string }[] = [
  { key: "all", label: "All" },
  { key: "cash", label: "Cash" },
  { key: "upi", label: "UPI" },
  { key: "credit", label: "Credit" },
];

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

function TransactionCard({ tx, onClick }: { tx: ReceiptType; onClick: () => void }) {
  const cashPayment = tx.payments.find((p) => p.method === "cash");
  const upiPayment = tx.payments.find((p) => p.method === "upi");

  return (
    <button
      type="button"
      onClick={onClick}
      className="w-full rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-100 text-left active:scale-[0.98] transition-transform min-h-[48px]"
    >
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2 flex-wrap">
          <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ${kindColor(tx.kind)}`}>
            {kindLabel(tx.kind)}
          </span>
          {tx.reversed_at && <span className="text-xs font-semibold text-amber-800">Reversed</span>}
          {tx.product && (
            <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-700">
              <Package className="w-3 h-3 text-emerald-600" />
              {tx.product.display_name} • {formatQuantity(tx.product.quantity, tx.product.unit)}
            </span>
          )}
        </div>
        <span className="text-lg font-bold text-[#102a43]">
          {formatPaiseShort(tx.total_paise)}
        </span>
      </div>

      <div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-slate-500">
        {cashPayment && <span>Cash {formatPaiseShort(cashPayment.amount_paise)}</span>}
        {upiPayment && (
          <span className="inline-flex items-center gap-1">
            UPI {formatPaiseShort(upiPayment.amount_paise)}
            {upiPayment.verification_status === "pending_verification" && (
              <span className="text-amber-600 font-medium">(pending)</span>
            )}
          </span>
        )}
        {tx.credit_paise > 0 && (
          <span className="text-amber-600 font-medium">
            Credit {formatPaiseShort(tx.credit_paise)}
          </span>
        )}
      </div>

      <div className="mt-2 flex items-center justify-between text-xs text-slate-400">
        {tx.customer_id ? (
          <span className="truncate max-w-[50%]">{tx.customer_name ?? "Customer"}</span>
        ) : (
          <span>Walk-in</span>
        )}
        <span>{formatDateTime(tx.occurred_at)}</span>
      </div>
    </button>
  );
}

export function TransactionsPage() {
  const { label } = useInterfaceLanguage();
  const { refreshVersion, openVoice } = useWorkspace();
  const [filter, setFilter] = useState<MethodFilter>("all");
  const [allItems, setAllItems] = useState<ReceiptType[]>([]);
  const [cursor, setCursor] = useState<string | null>(null);
  const [loadingMore, setLoadingMore] = useState(false);
  const [selectedTx, setSelectedTx] = useState<ReceiptType | null>(null);

  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const invalidDates = Boolean(from && to && from > to);
  const fetchParams = {
    method: filter === "all" ? undefined : filter,
    from: invalidDates ? undefined : from,
    to: invalidDates ? undefined : to,
  };

  const { data, loading, error, refetch } = useApi(
    () => api.getTransactions(fetchParams),
    [filter, from, to, refreshVersion],
  );

  React.useEffect(() => {
    if (data) {
      setAllItems(data.items);
      setCursor(data.next_cursor);
    }
  }, [data]);

  const handleFilterChange = useCallback((key: MethodFilter) => {
    setFilter(key);
    setAllItems([]);
    setCursor(null);
  }, []);

  const loadMore = useCallback(async () => {
    if (!cursor || loadingMore) return;
    setLoadingMore(true);
    try {
      const page = await api.getTransactions({ ...fetchParams, cursor });
      setAllItems((prev) => [...prev, ...page.items]);
      setCursor(page.next_cursor);
    } catch {
      // silent
    } finally {
      setLoadingMore(false);
    }
  }, [cursor, loadingMore, fetchParams]);

  if (error) {
    return <ErrorState message={error} onRetry={refetch} />;
  }

  return (
    <div className="min-h-screen bg-slate-50 pb-24">
      <header className="bg-gradient-to-r from-[#102a43] to-[#243b53] rounded-2xl px-5 pb-5 pt-6">
        <h1 className="text-xl font-bold text-white">{label("Transaction History")}</h1>
      </header>

      <div className="mx-auto max-w-3xl px-2 space-y-4 pt-3">
        <div className="flex gap-2 overflow-x-auto py-1 no-scrollbar">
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

        <div className="flex flex-wrap gap-3 text-sm">
          <label>{label("From")} <input type="date" value={from} onChange={(event) => setFrom(event.target.value)} /></label>
          <label>{label("To")} <input type="date" value={to} onChange={(event) => setTo(event.target.value)} /></label>
          {invalidDates && <p role="alert">Choose a start date on or before the end date.</p>}
        </div>

        {loading && (
          <div className="space-y-3">
            <SkeletonCard />
            <SkeletonCard />
            <SkeletonCard />
          </div>
        )}

        {!loading && allItems.length === 0 && (
          <EmptyState
            icon={Mic}
            title="No transactions yet"
            description="Use the voice copilot to record your first sale!"
            actionLabel="Record Sale"
            onAction={() => openVoice()}
          />
        )}

        {!loading && allItems.length > 0 && (
          <div className="space-y-3">
            {allItems.map((tx) => (
              <TransactionCard
                key={tx.transaction_id}
                tx={tx}
                onClick={() => setSelectedTx(tx)}
              />
            ))}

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
      </div>

      {selectedTx && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Transaction Receipt"
          className="fixed inset-0 z-40 bg-black/35 backdrop-blur-xs flex items-end sm:items-center justify-center p-4"
          onClick={() => setSelectedTx(null)}
        >
          <div
            className="max-h-[85dvh] overflow-y-auto w-full max-w-md rounded-2xl bg-white p-5 shadow-2xl space-y-4"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between">
              <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ${kindColor(selectedTx.kind)}`}>
                {kindLabel(selectedTx.kind)} Receipt
              </span>
              {selectedTx.reversed_at && <span className="text-xs font-semibold text-amber-800">Reversed · {formatDateTime(selectedTx.reversed_at)}</span>}
              <button
                type="button"
                onClick={() => setSelectedTx(null)}
                className="min-w-[40px] min-h-[40px] rounded-xl flex items-center justify-center text-slate-500 hover:bg-slate-100"
                aria-label={label("Close receipt")}
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            {selectedTx.customer_name && <p className="text-sm">{selectedTx.customer_name}</p>}
            <p className="text-3xl font-bold text-[#102a43]">{formatPaiseShort(selectedTx.total_paise)}</p>
            {selectedTx.product && (
              <p className="text-sm font-medium text-slate-700">
                Item: {selectedTx.product.display_name} ({formatQuantity(selectedTx.product.quantity, selectedTx.product.unit)})
              </p>
            )}
            <div className="space-y-2 border-t border-slate-100 pt-3 text-sm">
              {selectedTx.payments.map((p, i) => (
                <div key={i} className="flex items-center justify-between">
                  <span className="text-slate-600 flex items-center gap-1.5">
                    {kindLabel(p.method)}
                    {p.verification_status === "pending_verification" && (
                      <span className="inline-flex items-center gap-1 text-xs text-amber-700 bg-amber-50 px-2 py-0.5 rounded-full">
                        <AlertTriangle className="w-3 h-3" />
                        {label("Pending verification")}
                      </span>
                    )}
                  </span>
                  <span className="font-semibold text-[#102a43]">{formatPaiseShort(p.amount_paise)}</span>
                </div>
              ))}
              {selectedTx.credit_paise > 0 && (
                <div className="flex items-center justify-between">
                  <span className="text-amber-700">Credit / Udhaar</span>
                  <span className="font-semibold text-amber-700">{formatPaiseShort(selectedTx.credit_paise)}</span>
                </div>
              )}
            </div>
            <div className="border-t border-slate-100 pt-3 text-xs text-slate-400 space-y-1">
              <p>Occurred: {formatDateTime(selectedTx.occurred_at)}</p>
              <p className="font-mono break-all">ID: {selectedTx.transaction_id}</p>
            </div>
            {!selectedTx.reversed_at && (
              <ReversalCard key={selectedTx.transaction_id} transactions={[selectedTx]}
                onReversed={(updated) => setSelectedTx({ ...selectedTx, ...updated })} />
            )}
          </div>
        </div>
      )}
    </div>
  );
}
