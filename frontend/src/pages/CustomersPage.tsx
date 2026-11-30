import { useInterfaceLanguage } from "@/lib/interfaceLanguage";
import React, { useState, useCallback, useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import {
  Search,
  Users,
  ChevronRight,
  ChevronDown,
  Plus,
} from "lucide-react";
import { api } from "@/api";
import { useApi } from "@/hooks/useApi";
import { useWorkspace } from "@/contexts/WorkspaceContext";
import { formatPaiseShort } from "@/lib/utils";
import type { Customer, Paginated } from "@/types";
import { LoadingSpinner } from "@/components/LoadingSpinner";
import { ErrorState } from "@/components/ErrorState";
import { EmptyState } from "@/components/EmptyState";

/* ------------------------------------------------------------------ */
/*  Skeleton card                                                      */
/* ------------------------------------------------------------------ */

function SkeletonCard() {
  return (
    <div className="rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-100 animate-pulse">
      <div className="flex items-center gap-3">
        <div className="h-10 w-10 rounded-full bg-slate-200" />
        <div className="flex-1">
          <div className="h-4 w-28 rounded bg-slate-200" />
          <div className="mt-2 h-3 w-20 rounded bg-slate-200" />
        </div>
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/*  Customer card                                                      */
/* ------------------------------------------------------------------ */

interface CustomerCardProps {
  customer: Customer;
  onClick: () => void;
}

function CustomerCard({ customer, onClick }: CustomerCardProps) {
  const initial = customer.display_name?.charAt(0)?.toUpperCase() ?? "?";
  const hasBalance = customer.outstanding_paise > 0;

  return (
    <button
      type="button"
      onClick={onClick}
      className="flex w-full items-center gap-3 rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-100 text-left active:scale-[0.98] transition-transform min-h-[48px]"
    >
      {/* Avatar */}
      <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-[#102a43] text-sm font-bold text-white">
        {initial}
      </div>

      {/* Name & balance */}
      <div className="flex-1 min-w-0">
        <p className="text-sm font-semibold text-[#102a43] truncate">
          {customer.display_name}
        </p>
        {hasBalance && (
          <p className="mt-0.5 text-xs font-medium text-amber-600">
            Due: {formatPaiseShort(customer.outstanding_paise)}
          </p>
        )}
        {!hasBalance && (
          <p className="mt-0.5 text-xs text-emerald-600 font-medium">
            No dues
          </p>
        )}
      </div>

      {/* Chevron */}
      <ChevronRight className="h-5 w-5 shrink-0 text-slate-300" />
    </button>
  );
}

/* ------------------------------------------------------------------ */
/*  Inline add customer form                                           */
/* ------------------------------------------------------------------ */

interface AddFormProps {
  onCreated: (c: Customer) => void;
  onCancel: () => void;
}

function AddCustomerForm({ onCreated, onCancel }: AddFormProps) {
  const [name, setName] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = name.trim();
    if (!trimmed) return;
    setSubmitting(true);
    setError(null);
    try {
      const c = await api.createCustomer(trimmed);
      onCreated(c);
    } catch (err: any) {
      setError(err?.message ?? "Failed to create customer");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-100 space-y-3"
    >
      <label className="block text-sm font-medium text-[#102a43]">
        Customer Name
      </label>
      <input
        type="text"
        value={name}
        onChange={(e) => setName(e.target.value)}
        placeholder="Enter customer name"
        autoFocus
        className="w-full min-h-[48px] rounded-lg border border-slate-300 px-4 py-2.5 text-base text-[#102a43] placeholder:text-slate-400 focus:border-emerald-400 focus:outline-none focus:ring-2 focus:ring-emerald-100"
      />
      {error && <p className="text-xs text-red-500">{error}</p>}
      <div className="flex gap-2">
        <button
          type="submit"
          disabled={submitting || !name.trim()}
          className="flex-1 min-h-[48px] rounded-xl bg-emerald-500 px-4 py-3 text-base font-semibold text-white shadow-sm active:scale-95 transition-transform disabled:opacity-50"
        >
          {submitting ? "Adding…" : "Add Customer"}
        </button>
        <button
          type="button"
          onClick={onCancel}
          className="min-h-[48px] rounded-xl bg-slate-100 px-4 py-3 text-base font-medium text-slate-600 active:scale-95 transition-transform"
        >
          Cancel
        </button>
      </div>
    </form>
  );
}

/* ------------------------------------------------------------------ */
/*  CustomersPage                                                      */
/* ------------------------------------------------------------------ */

export function CustomersPage() {
  const { label } = useInterfaceLanguage();
  const navigate = useNavigate();
  const { refreshVersion } = useWorkspace();
  const [searchTerm, setSearchTerm] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [allItems, setAllItems] = useState<Customer[]>([]);
  const [cursor, setCursor] = useState<string | null>(null);
  const [loadingMore, setLoadingMore] = useState(false);
  const [showAddForm, setShowAddForm] = useState(false);
  const debounceRef = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);

  // Debounce search
  useEffect(() => {
    debounceRef.current = setTimeout(() => {
      setDebouncedSearch(searchTerm);
    }, 300);
    return () => clearTimeout(debounceRef.current);
  }, [searchTerm]);

  // Fetch customers
  const fetchParams = debouncedSearch ? { q: debouncedSearch } : {};
  const { data, loading, error, refetch } = useApi(
    () => api.getCustomers(fetchParams),
    [debouncedSearch, refreshVersion],
  );

  // Sync data
  useEffect(() => {
    if (data) {
      setAllItems(data.items);
      setCursor(data.next_cursor);
    }
  }, [data]);

  // Load more
  const loadMore = useCallback(async () => {
    if (!cursor || loadingMore) return;
    setLoadingMore(true);
    try {
      const page = await api.getCustomers({ ...fetchParams, cursor });
      setAllItems((prev) => [...prev, ...page.items]);
      setCursor(page.next_cursor);
    } catch {
      // silent
    } finally {
      setLoadingMore(false);
    }
  }, [cursor, loadingMore, fetchParams]);

  // Handle customer created
  const handleCustomerCreated = (c: Customer) => {
    setShowAddForm(false);
    refetch();
  };

  /* ---- Error ---- */
  if (error) {
    return <ErrorState message={error} onRetry={refetch} />;
  }

  return (
    <div className="min-h-screen bg-slate-50 pb-24">
      {/* Header */}
      <header className="bg-gradient-to-r from-[#102a43] to-[#243b53] px-5 pb-5 pt-6">
        <div className="flex items-center justify-between">
          <h1 className="text-xl font-bold text-white">{label("Customers")}</h1>
          <button
            type="button"
            onClick={() => setShowAddForm(true)}
            className="flex h-10 w-10 items-center justify-center rounded-full bg-white/10 text-white active:scale-95 transition-transform"
            aria-label="Add customer"
          >
            <Plus className="h-5 w-5" />
          </button>
        </div>

        {/* Search */}
        <div className="relative mt-3">
          <Search className="absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search customers…"
            className="w-full min-h-[48px] rounded-xl bg-white/10 pl-10 pr-4 py-2.5 text-base text-white placeholder:text-slate-300 focus:bg-white/20 focus:outline-none focus:ring-2 focus:ring-emerald-400/50"
          />
        </div>
      </header>

      <div className="mx-auto max-w-lg px-4 -mt-2 space-y-3 pt-3">
        {/* Add customer form */}
        {showAddForm && (
          <AddCustomerForm
            onCreated={handleCustomerCreated}
            onCancel={() => setShowAddForm(false)}
          />
        )}

        {/* Loading */}
        {loading && (
          <div className="space-y-3">
            <SkeletonCard />
            <SkeletonCard />
            <SkeletonCard />
          </div>
        )}

        {/* Empty */}
        {!loading && allItems.length === 0 && !showAddForm && (
          <EmptyState
            icon={Users}
            title="No customers yet"
            description="Customers will appear here once you record transactions with them."
            actionLabel="Add Customer"
            onAction={() => setShowAddForm(true)}
          />
        )}

        {/* Customer list */}
        {!loading && allItems.length > 0 && (
          <div className="space-y-3">
            {allItems.map((c) => (
              <CustomerCard
                key={c.id}
                customer={c}
                onClick={() => navigate(`/customers/${c.id}`)}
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
      </div>
    </div>
  );
}
