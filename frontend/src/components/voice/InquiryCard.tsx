import { TrendingUp, Users, Package, Receipt as ReceiptIcon, Volume2 } from "lucide-react";
import { formatPaiseShort, formatQuantity, formatDateTime, kindLabel } from "@/lib/utils";
import type { Inquiry } from "@/types";

interface InquiryCardProps {
  inquiry: Inquiry;
  onSelectQueryCandidate?: (name: string) => void;
  onReplaySpeech?: (text: string, locale: string) => void;
}

export function InquiryCard({ inquiry, onSelectQueryCandidate, onReplaySpeech }: InquiryCardProps) {
  const data = inquiry.data;
  const speechText = inquiry.speech?.text || inquiry.message;
  const speechLocale = inquiry.speech?.locale || "en-IN";

  return (
    <div className="rounded-xl bg-navy-50/85 border border-navy-200 p-3.5 space-y-3">
      {/* Spoken / visual answer */}
      <div className="flex items-start justify-between gap-2">
        <p className="text-sm font-medium text-navy-900 leading-snug">{speechText}</p>
        {onReplaySpeech && (
          <button
            type="button"
            onClick={() => onReplaySpeech(speechText, speechLocale)}
            className="min-w-[36px] min-h-[36px] rounded-lg bg-white border border-navy-200 flex items-center justify-center text-navy-600 hover:text-emerald-600 shrink-0"
            aria-label="Replay voice answer"
            title="Play response"
          >
            <Volume2 className="w-4 h-4" />
          </button>
        )}
      </div>

      {/* Candidate resolution for ambiguous queries */}
      {inquiry.candidate_customers && inquiry.candidate_customers.length > 0 && onSelectQueryCandidate && (
        <div className="flex flex-wrap gap-2">
          {inquiry.candidate_customers.map((c) => (
            <button
              key={c.id}
              type="button"
              onClick={() => onSelectQueryCandidate(c.display_name)}
              className="min-h-[40px] px-3 py-1.5 rounded-lg bg-white border border-navy-200 text-xs font-semibold text-navy-900 hover:bg-emerald-50 hover:border-emerald-300"
            >
              {c.display_name}
            </button>
          ))}
        </div>
      )}

      {inquiry.candidate_products && inquiry.candidate_products.length > 0 && onSelectQueryCandidate && (
        <div className="flex flex-wrap gap-2">
          {inquiry.candidate_products.map((p) => (
            <button
              key={p.id}
              type="button"
              onClick={() => onSelectQueryCandidate(p.display_name)}
              className="min-h-[40px] px-3 py-1.5 rounded-lg bg-white border border-navy-200 text-xs font-semibold text-navy-900 hover:bg-emerald-50 hover:border-emerald-300"
            >
              {p.display_name} ({p.unit})
            </button>
          ))}
        </div>
      )}

      {/* Structured Query Data */}
      {data && typeof data.sales_paise === "number" && (
        <div className="grid grid-cols-2 gap-2 text-xs">
          <div className="bg-white rounded-lg p-2.5 border border-navy-100">
            <div className="text-navy-500">Sales</div>
            <div className="text-sm font-bold text-emerald-700 mt-0.5">{formatPaiseShort(data.sales_paise)}</div>
          </div>
          <div className="bg-white rounded-lg p-2.5 border border-navy-100">
            <div className="text-navy-500">Cash Collected</div>
            <div className="text-sm font-bold text-navy-900 mt-0.5">{formatPaiseShort(data.cash_collected_paise)}</div>
          </div>
          <div className="bg-white rounded-lg p-2.5 border border-navy-100">
            <div className="text-navy-500">UPI Recorded</div>
            <div className="text-sm font-bold text-navy-900 mt-0.5">{formatPaiseShort(data.upi_collected_paise)}</div>
          </div>
          <div className="bg-white rounded-lg p-2.5 border border-navy-100">
            <div className="text-navy-500">Expenses</div>
            <div className="text-sm font-bold text-amber-700 mt-0.5">{formatPaiseShort(data.expenses_paise)}</div>
          </div>
        </div>
      )}

      {data?.current && data?.previous && (
        <div className="grid grid-cols-2 gap-2 text-xs">
          <div className="bg-white rounded-lg p-2.5 border border-emerald-200">
            <div className="flex items-center gap-1 text-navy-500">
              <TrendingUp className="w-3.5 h-3.5 text-emerald-600" />
              This Week
            </div>
            <div className="text-sm font-bold text-navy-900 mt-0.5">{formatPaiseShort(data.current.sales_paise)}</div>
          </div>
          <div className="bg-white rounded-lg p-2.5 border border-navy-100">
            <div className="text-navy-500">Last Week</div>
            <div className="text-sm font-bold text-navy-700 mt-0.5">{formatPaiseShort(data.previous.sales_paise)}</div>
          </div>
        </div>
      )}

      {data?.customers && data.customers.length > 0 && (
        <div className="bg-white rounded-lg p-2.5 border border-navy-100 space-y-1.5">
          <div className="flex items-center gap-1.5 text-xs font-semibold text-navy-700">
            <Users className="w-3.5 h-3.5 text-amber-600" />
            <span>Customers with pending credit</span>
          </div>
          <div className="divide-y divide-navy-50">
            {data.customers.slice(0, 5).map((c) => (
              <div key={c.id} className="py-1 flex items-center justify-between text-xs">
                <span className="font-medium text-navy-800">{c.display_name}</span>
                <span className="font-bold text-amber-700">{formatPaiseShort(c.outstanding_paise)}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {data?.customer && !data?.transactions && (
        <div className="bg-white rounded-lg p-2.5 border border-navy-100 flex items-center justify-between text-xs">
          <span className="font-semibold text-navy-800">{data.customer.display_name}</span>
          <span className="font-bold text-amber-700">
            Due: {formatPaiseShort(data.customer.outstanding_paise)}
          </span>
        </div>
      )}

      {data?.transactions && (
        <div className="bg-white rounded-lg p-2.5 border border-navy-100 space-y-1.5">
          <div className="flex items-center gap-1.5 text-xs font-semibold text-navy-700">
            <ReceiptIcon className="w-3.5 h-3.5 text-navy-600" />
            <span>Recent History ({data.customer?.display_name})</span>
          </div>
          {data.transactions.length === 0 ? (
            <p className="text-xs text-navy-400">No recorded transactions yet.</p>
          ) : (
            <div className="divide-y divide-navy-50">
              {data.transactions.slice(0, 5).map((tx) => (
                <div key={tx.transaction_id} className="py-1.5 flex items-center justify-between text-xs">
                  <div>
                    <span className="font-medium text-navy-800">{kindLabel(tx.kind)}</span>
                    <span className="text-navy-400 ml-1.5">{formatDateTime(tx.occurred_at)}</span>
                  </div>
                  <span className="font-bold text-navy-900">{formatPaiseShort(tx.total_paise)}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {data?.product && (
        <div className="bg-white rounded-lg p-2.5 border border-navy-100 flex items-center justify-between text-xs">
          <span className="inline-flex items-center gap-1.5 font-semibold text-navy-800">
            <Package className="w-3.5 h-3.5 text-emerald-600" />
            {data.product.display_name}
          </span>
          <span className="font-bold text-navy-900">
            {data.product.unit_price_paise !== null
              ? `${formatPaiseShort(data.product.unit_price_paise)} / ${data.product.unit}`
              : "Price not set"}
          </span>
        </div>
      )}

      {data?.products && data.products.length > 0 && (
        <div className="bg-white rounded-lg p-2.5 border border-navy-100 space-y-1.5">
          <div className="flex items-center gap-1.5 text-xs font-semibold text-navy-700">
            <Package className="w-3.5 h-3.5 text-emerald-600" />
            <span>Top Selling Products</span>
          </div>
          <div className="divide-y divide-navy-50">
            {data.products.slice(0, 5).map((p) => (
              <div key={p.id} className="py-1 flex items-center justify-between text-xs">
                <span className="font-medium text-navy-800">
                  {p.display_name} ({formatQuantity(p.quantity, p.unit)})
                </span>
                <span className="font-bold text-emerald-700">{formatPaiseShort(p.sales_paise)}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
