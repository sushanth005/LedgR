import { useState } from "react";
import { api } from "@/api";
import { useWorkspace } from "@/contexts/WorkspaceContext";
import { formatDateTime, formatPaiseShort, idempotencyKey, kindLabel } from "@/lib/utils";
import type { Receipt } from "@/types";

export function ReversalCard({ transactions, onReversed }: {
  transactions: Receipt[];
  onReversed?: (receipt: Receipt) => void;
}) {
  const { triggerRefresh } = useWorkspace();
  const [selection, setSelection] = useState<{ receipt: Receipt; key: string } | null>(null);
  const [done, setDone] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const options = transactions.filter((receipt) => !done.includes(receipt.transaction_id));

  async function reverse() {
    if (!selection || busy) return;
    setBusy(true);
    setError("");
    try {
      const updated = await api.reverseTransaction(selection.receipt.transaction_id, selection.key);
      setDone((ids) => [...ids, updated.transaction_id]);
      setSelection(null);
      onReversed?.(updated);
      triggerRefresh();
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "Could not reverse the transaction.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-2 text-sm">
      {!options.length && <p>No eligible recent transactions.</p>}
      {options.map((receipt) => (
        <button type="button" key={receipt.transaction_id} disabled={busy}
          onClick={() => {
            if (selection?.receipt.transaction_id !== receipt.transaction_id) {
              setSelection({ receipt, key: idempotencyKey() });
            }
            setError("");
          }}
          className="block w-full rounded-lg bg-white border border-navy-200 p-2.5 text-left">
          {onReversed ? "Review reversal" : `${kindLabel(receipt.kind)} · ${formatPaiseShort(receipt.total_paise)} · ${formatDateTime(receipt.occurred_at)}`}
        </button>
      ))}
      {selection && (
        <div className="space-y-2 rounded-lg border border-amber-300 bg-amber-50 p-3">
          <p>Reverse this {kindLabel(selection.receipt.kind).toLowerCase()} of {formatPaiseShort(selection.receipt.total_paise)}?</p>
          {selection.receipt.payments.map((payment) => (
            <p key={payment.method}>{kindLabel(payment.method)} {payment.direction === "in" ? "decreases" : "increases"} by {formatPaiseShort(payment.amount_paise)}.</p>
          ))}
          {selection.receipt.credit_paise > 0 && <p>Customer credit decreases by {formatPaiseShort(selection.receipt.credit_paise)}.</p>}
          {selection.receipt.kind === "repayment" && <p>Customer credit increases by {formatPaiseShort(selection.receipt.total_paise)}.</p>}
          <button type="button" disabled={busy} onClick={reverse}
            className="min-h-11 rounded-lg bg-navy-900 px-3 text-white disabled:opacity-50">Confirm reversal</button>
        </div>
      )}
      {error && <p role="alert">{error}</p>}
      {!!done.length && !selection && <p role="status">Transaction reversed.</p>}
    </div>
  );
}
