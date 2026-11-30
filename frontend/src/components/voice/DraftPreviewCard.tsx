import { useInterfaceLanguage } from "@/lib/interfaceLanguage";
import { Check, CheckCircle2, AlertTriangle, Package, User, RefreshCw, Loader2, XCircle } from "lucide-react";
import { formatPaiseShort, formatQuantity, kindLabel, kindColor } from "@/lib/utils";
import { useEffect, useState } from "react";
import { api } from "@/api";
import type { Customer, Draft } from "@/types";
import type { VoiceLabels } from "@/lib/voiceLabels";

interface DraftPreviewCardProps {
  labels: VoiceLabels;
  draft: Draft;
  loading: boolean;
  offline: boolean;
  onSelectCustomer: (customerId: string) => void;
  onAddCustomer: (name: string) => void;
  onSelectProduct: (productId: string) => void;
  onQuickTurn: (transcript: string) => void;
  onEnableReplace: () => void;
  onConfirm: () => void;
  onCancel: () => void;
}

export function DraftPreviewCard({
  labels,
  draft,
  loading,
  offline,
  onSelectCustomer,
  onAddCustomer,
  onSelectProduct,
  onQuickTurn,
  onEnableReplace,
  onConfirm,
  onCancel,
}: DraftPreviewCardProps) {
  const { label } = useInterfaceLanguage();
  const isReady = draft.status === "awaiting_confirmation";
  const isClarifying = draft.status === "clarification_required";

  const showSearch = isClarifying && draft.clarification_code === "customer_required" &&
    draft.candidate_customers.length === 0;
  const [search, setSearch] = useState("");
  const [options, setOptions] = useState<Customer[]>([]);
  const [searchStatus, setSearchStatus] = useState("");
  useEffect(() => {
    if (!showSearch || offline) return;
    let current = true;
    setOptions([]);
    setSearchStatus("Searching…");
    const timer = window.setTimeout(() => {
      api.getCustomers({ q: search.trim(), limit: 8 }).then(({ items }) => {
        if (!current) return;
        setOptions(items);
        setSearchStatus(items.length ? "" : "No matching customers");
      }).catch(() => {
        if (current) setSearchStatus("Search unavailable. Edit your search to retry.");
      });
    }, 180);
    return () => { current = false; window.clearTimeout(timer); };
  }, [showSearch, offline, search, draft.id]);

  return (
    <div
      className={`rounded-xl border p-3.5 space-y-3 transition-colors ${
        isReady
          ? "bg-emerald-50/60 border-emerald-200"
          : "bg-amber-50/60 border-amber-200"
      }`}
    >
      {/* Header: Intent + Revision + Validation status */}
      <div className="flex items-center justify-between gap-2 flex-wrap">
        <div className="flex items-center gap-2 flex-wrap">
          <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ${kindColor(draft.intent)}`}>
            {kindLabel(draft.intent)}
          </span>
          <span className="text-[11px] font-mono text-navy-500 bg-white/80 px-2 py-0.5 rounded border border-navy-200/70">
            Rev #{draft.revision}
          </span>
        </div>
        {isReady ? (
          <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 bg-emerald-100 px-2.5 py-0.5 rounded-full">
            <CheckCircle2 className="w-3.5 h-3.5" />
            {label("Validated")}
          </span>
        ) : (
          <span className="inline-flex items-center gap-1 text-xs font-semibold text-amber-800 bg-amber-100 px-2.5 py-0.5 rounded-full">
            <AlertTriangle className="w-3.5 h-3.5" />
            {label("Needs clarification")}
          </span>
        )}
      </div>

      {/* Entities: Customer + Product */}
      <div className="flex flex-wrap gap-2 text-xs">
        <div className="inline-flex items-center gap-1.5 bg-white/90 border border-navy-200/70 rounded-lg px-2.5 py-1.5 text-navy-800 font-medium">
          <User className="w-3.5 h-3.5 text-navy-500" />
          <span>{draft.customer_name || (draft.credit_paise > 0 || draft.intent === "repayment" ? "Customer unresolved" : "Walk-in customer")}</span>
        </div>
        {draft.product && (
          <div className="inline-flex items-center gap-1.5 bg-white/90 border border-navy-200/70 rounded-lg px-2.5 py-1.5 text-navy-800 font-medium">
            <Package className="w-3.5 h-3.5 text-emerald-600" />
            <span>
              {draft.product.display_name} • {formatQuantity(draft.product.quantity ?? draft.product_quantity?.quantity, draft.product.unit)}
            </span>
          </div>
        )}
      </div>

      {/* Total & Split Amounts */}
      <div className="bg-white/90 rounded-xl p-3 border border-navy-100 space-y-2.5">
        <div className="flex items-baseline justify-between">
          <span className="text-xs font-medium text-navy-500 uppercase tracking-wide">{labels.total}</span>
          <span className={`text-2xl font-bold ${draft.total_paise === null ? "text-amber-600" : "text-navy-900"}`}>
            {formatPaiseShort(draft.total_paise)}
          </span>
        </div>

        {draft.total_inferred && (
          <p className="text-[11px] text-navy-600">Total calculated from cash and UPI. Review before saving.</p>
        )}

        <div className="grid grid-cols-3 gap-2 text-xs">
          <div className={`rounded-lg p-2 border ${draft.cash_paise > 0 ? "bg-emerald-50 border-emerald-200" : "bg-navy-50/50 border-navy-100"}`}>
            <div className="text-navy-500 flex items-center gap-1">
              {draft.cash_paise > 0 && <CheckCircle2 className="w-3 h-3 text-emerald-600" />}
              <span>{labels.cash}</span>
            </div>
            <div className="font-semibold text-navy-900 mt-0.5">{formatPaiseShort(draft.cash_paise)}</div>
          </div>

          <div className={`rounded-lg p-2 border ${draft.upi_paise > 0 ? "bg-amber-50 border-amber-200" : "bg-navy-50/50 border-navy-100"}`}>
            <div className="text-navy-500 flex items-center gap-1">
              {draft.upi_paise > 0 && <AlertTriangle className="w-3 h-3 text-amber-600" />}
              <span>UPI</span>
            </div>
            <div className="font-semibold text-navy-900 mt-0.5">{formatPaiseShort(draft.upi_paise)}</div>
            {draft.upi_paise > 0 && (
              <div className="text-[10px] font-medium text-amber-700 mt-0.5">Pending verification</div>
            )}
          </div>

          <div className={`rounded-lg p-2 border ${draft.credit_paise > 0 ? "bg-amber-50 border-amber-200" : "bg-navy-50/50 border-navy-100"}`}>
            <div className="text-navy-500 flex items-center gap-1">
              {draft.credit_paise > 0 && <AlertTriangle className="w-3 h-3 text-amber-600" />}
              <span>{labels.credit}</span>
            </div>
            <div className="font-semibold text-navy-900 mt-0.5">{formatPaiseShort(draft.credit_paise)}</div>
          </div>
        </div>
      </div>

      {/* Clarification interface */}
      {isClarifying && draft.clarification && (
        <div className="rounded-lg bg-amber-100/80 border border-amber-300 p-3 space-y-2.5">
          <div className="flex items-start gap-2 text-xs font-medium text-amber-950">
            <AlertTriangle className="w-4 h-4 text-amber-700 shrink-0 mt-0.5" />
            <span>{draft.clarification}</span>
          </div>

          {/* Candidate Customers */}
          {draft.candidate_customers && draft.candidate_customers.length > 0 && (
            <div className="space-y-1.5">
              <p className="text-[11px] font-semibold text-amber-900">Select customer:</p>
              <div className="flex flex-wrap gap-2">
                {draft.candidate_customers.map((c) => (
                  <button
                    key={c.id}
                    type="button"
                    disabled={loading || offline}
                    onClick={() => onSelectCustomer(c.id)}
                    className="min-h-[44px] px-3.5 py-2 rounded-lg bg-white border border-amber-300 text-xs font-semibold text-navy-900 hover:bg-amber-50 active:scale-95 transition disabled:opacity-50"
                  >
                    {c.display_name}
                  </button>
                ))}
              </div>
            </div>
          )}

          {showSearch && (
            <div className="space-y-2">
              <label className="block text-xs font-semibold text-amber-900">
                {label("Search existing customers")}
                <input value={search} onChange={(event) => setSearch(event.target.value)}
                  disabled={offline} maxLength={100}
                  className="mt-1 min-h-[44px] w-full rounded-lg border border-amber-300 bg-white px-3" />
              </label>
              {!offline && searchStatus && <p role="status" className="text-xs">{searchStatus}</p>}
              <div className="flex flex-wrap gap-2">
                {options.map((customer) => (
                  <button key={customer.id} type="button" disabled={loading || offline}
                    onClick={() => onSelectCustomer(customer.id)}
                    className="min-h-[44px] rounded-lg border border-amber-300 bg-white px-3 text-xs">
                    {customer.display_name}
                  </button>
                ))}
              </div>
            </div>
          )}

          {draft.clarification_code === "customer_required" && draft.intent === "sale" &&
            draft.candidate_customers.length === 0 && (
            <form
              key={draft.suggested_customer_name ?? ""}
              onSubmit={(event) => {
                event.preventDefault();
                const name = String(new FormData(event.currentTarget).get("customerName") ?? "").trim();
                if (name) onAddCustomer(name);
              }}
              className="space-y-2"
            >
              <label className="block text-xs font-semibold text-amber-900">
                {labels.newCustomer}
                <input
                  name="customerName"
                  defaultValue={draft.suggested_customer_name}
                  required
                  maxLength={100}
                  disabled={loading || offline}
                  className="mt-1 min-h-[44px] w-full rounded-lg border border-amber-300 bg-white px-3 text-navy-900"
                />
              </label>
              <button type="submit" disabled={loading || offline}
                className="min-h-[44px] rounded-lg border border-amber-300 bg-white px-3 text-xs font-semibold text-navy-900 disabled:opacity-50">
                {labels.addCustomer}
              </button>
            </form>
          )}

          {/* Candidate Products */}
          {draft.candidate_products && draft.candidate_products.length > 0 && (
            <div className="space-y-1.5">
              <p className="text-[11px] font-semibold text-amber-900">Select product:</p>
              <div className="flex flex-wrap gap-2">
                {draft.candidate_products.map((p) => (
                  <button
                    key={p.id}
                    type="button"
                    disabled={loading || offline}
                    onClick={() => onSelectProduct(p.id)}
                    className="min-h-[44px] px-3.5 py-2 rounded-lg bg-white border border-amber-300 text-xs font-semibold text-navy-900 hover:bg-amber-50 active:scale-95 transition disabled:opacity-50"
                  >
                    {p.display_name} ({p.unit})
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Payment method quick selectors */}
          {draft.clarification_code === "payment_required" && (
            <div className="space-y-1.5">
              <p className="text-[11px] font-semibold text-amber-900">Select payment method:</p>
              <div className="flex flex-wrap gap-2">
                {["cash", "upi", ...(draft.intent === "sale" ? ["credit"] : [])].map((method) => (
                  <button
                    key={method}
                    type="button"
                    disabled={loading || offline}
                    onClick={() => onQuickTurn(method)}
                    className="min-h-[44px] px-3.5 py-2 rounded-lg bg-white border border-amber-300 text-xs font-semibold text-navy-900 hover:bg-amber-50 active:scale-95 transition disabled:opacity-50"
                  >
                    {kindLabel(method)}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Restatement helper when amount is ambiguous */}
          {draft.clarification_code === "amount_clarification" && (
            <button
              type="button"
              onClick={onEnableReplace}
              className="inline-flex items-center gap-1.5 text-xs font-semibold text-navy-800 bg-white/90 border border-amber-300 rounded-lg px-3 py-2 min-h-[40px] hover:bg-white"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              Restate full transaction in input below
            </button>
          )}
        </div>
      )}

      {/* Action Buttons: Explicit Approval & Cancellation */}
      <div className="flex gap-2.5 pt-1">
        <button
          type="button"
          onClick={onConfirm}
          disabled={!isReady || loading || offline}
          className="flex-1 min-h-[48px] rounded-xl bg-emerald-600 text-white font-semibold text-sm hover:bg-emerald-700 active:scale-[0.98] transition disabled:opacity-45 disabled:cursor-not-allowed flex items-center justify-center gap-2 shadow-sm"
        >
          {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Check className="w-4 h-4" />}
          {labels.confirm}
        </button>
        <button
          type="button"
          onClick={onCancel}
          disabled={loading || offline}
          className="min-h-[48px] px-4 rounded-xl bg-white border border-navy-200 text-navy-700 font-semibold text-sm hover:bg-navy-50 active:scale-[0.98] transition disabled:opacity-45 flex items-center justify-center gap-1.5"
        >
          <XCircle className="w-4 h-4 text-navy-500" />
          {labels.cancel}
        </button>
      </div>

      {isReady && (
        <p className="text-[11px] text-navy-600 text-center">
          Dictate a correction (e.g. &ldquo;Cash ₹250&rdquo;) or say &ldquo;Confirm&rdquo; / &ldquo;Save చెయ్యి&rdquo; / &ldquo;हाँ सेव करो&rdquo;.
        </p>
      )}
    </div>
  );
}
