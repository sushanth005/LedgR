import { useInterfaceLanguage } from "@/lib/interfaceLanguage";
import React from "react";
import { useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, Mic, User, Package } from "lucide-react";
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
import type { Receipt } from "@/types";
import { LoadingSpinner } from "@/components/LoadingSpinner";
import { ErrorState } from "@/components/ErrorState";

/* ------------------------------------------------------------------ */
/*  Transaction card (compact, same style as TransactionsPage)         */
/* ------------------------------------------------------------------ */

function TxCard({ tx }: { tx: Receipt }) {
  const cashPayment = tx.payments.find((p) => p.method === "cash");
  const upiPayment = tx.payments.find((p) => p.method === "upi");

  return (
    <div className="rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-100">
      {/* Kind + total */}
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2 flex-wrap">
          <span
            className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ${kindColor(tx.kind)}`}
          >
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

      {/* Payment breakdown */}
      <div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-slate-500">
        {cashPayment && (
          <span>Cash {formatPaiseShort(cashPayment.amount_paise)}</span>
        )}
        {upiPayment && (
          <span>UPI {formatPaiseShort(upiPayment.amount_paise)}{upiPayment.verification_status === "pending_verification" ? " (pending)" : ""}</span>
        )}
        {tx.credit_paise > 0 && (
          <span className="text-amber-600 font-medium">
            Credit {formatPaiseShort(tx.credit_paise)}
          </span>
        )}
      </div>

      {/* Timestamp */}
      <p className="mt-2 text-xs text-slate-400">
        {formatDateTime(tx.occurred_at)}
      </p>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/*  CustomerDetailPage                                                 */
/* ------------------------------------------------------------------ */

export function CustomerDetailPage() {
  const { label } = useInterfaceLanguage();
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const { refreshVersion, openVoice } = useWorkspace();

  const { data: customer, loading, error, refetch } = useApi(
    () => api.getCustomer(id!),
    [id, refreshVersion],
  );

  const [renameError, setRenameError] = React.useState("");
  const [renaming, setRenaming] = React.useState(false);
  const [aliasStatus, setAliasStatus] = React.useState("");
  const [savingAlias, setSavingAlias] = React.useState(false);
  async function addAlias(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const alias = String(new FormData(event.currentTarget).get("alias") ?? "").trim();
    if (!id || !alias) return;
    setAliasStatus("");
    setSavingAlias(true);
    try {
      await api.addCustomerAlias(id, alias);
      refetch();
    } catch (error) {
      setAliasStatus(error instanceof Error ? error.message : "Could not confirm alias.");
    } finally {
      setSavingAlias(false);
    }
  }

  /* ---- Loading ---- */
  if (loading) {
    return <LoadingSpinner message="Loading customer…" />;
  }

  /* ---- Error ---- */
  if (error) {
    return <ErrorState message={error} onRetry={refetch} />;
  }

  if (!customer) return null;

  const hasBalance = customer.outstanding_paise > 0;

  return (
    <div className="min-h-screen bg-slate-50 pb-24">
      {/* Header */}
      <header className="bg-gradient-to-r from-[#102a43] to-[#243b53] px-5 pb-6 pt-6">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={() => navigate("/customers")}
            className="flex h-10 w-10 items-center justify-center rounded-full bg-white/10 text-white active:scale-95 transition-transform"
            aria-label="Back to customers"
          >
            <ArrowLeft className="h-5 w-5" />
          </button>
          <div className="min-w-0">
            <h1 className="text-xl font-bold text-white truncate">
              {customer.display_name}
            </h1>
          </div>
        </div>
      </header>

      <div className="mx-auto max-w-lg px-4 -mt-3 space-y-4">
        {/* Outstanding balance card */}
        <section
          className={`rounded-xl p-5 shadow-sm ring-1 ${
            hasBalance
              ? "bg-amber-50 ring-amber-200"
              : "bg-emerald-50 ring-emerald-200"
          }`}
        >
          <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">
            Outstanding Balance
          </p>
          <p
            className={`mt-1 text-3xl font-bold ${
              hasBalance ? "text-amber-700" : "text-emerald-700"
            }`}
          >
            {formatPaiseShort(customer.outstanding_paise)}
          </p>
          {hasBalance && (
            <p className="mt-1 text-xs text-amber-600">
              Payment is pending from this customer
            </p>
          )}
          {!hasBalance && (
            <p className="mt-1 text-xs text-emerald-600">
              All dues cleared
            </p>
          )}
        </section>

        <form className="flex flex-wrap items-end gap-2" onSubmit={async (event) => {
          event.preventDefault();
          const name = String(new FormData(event.currentTarget).get("name")).trim();
          setRenameError("");
          setRenaming(true);
          try {
            await api.renameCustomer(customer.id, name);
            refetch();
          } catch (error) {
            setRenameError(error instanceof Error ? error.message : "Could not save customer name.");
          } finally {
            setRenaming(false);
          }
        }}>
          <label className="grid min-w-0 flex-1 text-sm font-semibold">{label("Customer name")}
            <input name="name" key={customer.display_name} defaultValue={customer.display_name}
              required maxLength={100} className="min-h-11 w-full min-w-0 rounded-lg border bg-white px-3" />
          </label>
          <button type="submit" disabled={renaming} className="min-h-11 rounded-lg bg-navy-900 px-3 text-white">
            {label("Save customer name")}
          </button>
          {renameError && <p role="alert" className="w-full text-sm text-red-700">{renameError}</p>}
        </form>

        {/* Record Repayment action */}
        {hasBalance && (
          <button
            type="button"
            onClick={() => openVoice(`${customer.display_name} repayment ₹`)}
            className="flex min-h-[52px] w-full items-center justify-center gap-2 rounded-xl bg-emerald-500 px-4 py-3 text-base font-semibold text-white shadow-sm active:scale-95 transition-transform"
          >
            <Mic className="h-5 w-5" />
            {label("Record Repayment")}
          </button>
        )}

        {hasBalance && (
          <button type="button" onClick={() => openVoice(`Payment reminder for ${customer.display_name}`)}
            className="min-h-[44px] rounded-lg bg-white px-4 text-sm font-semibold text-slate-800">
            Preview payment reminder
          </button>
        )}
        <form onSubmit={addAlias} className="flex flex-wrap items-end gap-2">
          <label className="text-sm font-semibold">
            Customer alias
            <input name="alias" required maxLength={100} className="block min-h-[44px] rounded-lg border px-3"/>
          </label>
          <button type="submit" disabled={savingAlias} className="min-h-[44px] rounded-lg bg-white px-3 text-sm">
            Confirm alias
          </button>
          {aliasStatus && <p role="alert" className="text-sm">{aliasStatus}</p>}
        </form>

        {/* Aliases */}
        {customer.aliases.length > 0 && (
          <section className="rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-100">
            <h2 className="text-sm font-semibold text-[#102a43]">
              Also known as
            </h2>
            <div className="mt-2 flex flex-wrap gap-2">
              {customer.aliases.map((alias) => (
                <span
                  key={alias}
                  className="inline-flex items-center rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600"
                >
                  {alias}
                </span>
              ))}
            </div>
          </section>
        )}

        {/* Recent transactions */}
        <section>
          <h2 className="mb-3 text-sm font-semibold text-[#102a43]">
            {label("Recent Transactions")}
          </h2>
          {customer.recent_transactions.length === 0 ? (
            <div className="flex flex-col items-center gap-2 py-8 text-center">
              <User className="h-8 w-8 text-slate-300" />
              <p className="text-sm text-slate-400">
                No transactions with this customer yet
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {customer.recent_transactions.map((tx) => (
                <TxCard key={tx.transaction_id} tx={tx} />
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
