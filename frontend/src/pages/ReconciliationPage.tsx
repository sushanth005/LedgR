import { useInterfaceLanguage } from "@/lib/interfaceLanguage";
import { useEffect, useState } from "react";
import { api } from "@/api";
import type { SmsEvidence } from "@/types";
import { formatDateTime, formatPaiseShort } from "@/lib/utils";

const labels = { simulated_match: "Simulated match", ambiguous: "Multiple candidates",
  unmatched: "Unmatched", reversed: "Payment reversed" };

export function ReconciliationPage() {
  const { label } = useInterfaceLanguage();
  const [items, setItems] = useState<SmsEvidence[]>([]);
  const [message, setMessage] = useState("");
  const [time, setTime] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const update = () => api.getSms().then((result) => setItems(result.items));
  useEffect(() => { void update().catch((failure) => setError(failure.message)); }, []);

  async function act(operation: () => Promise<unknown>) {
    setBusy(true);
    setError("");
    try {
      await operation();
      await update();
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : "Could not update simulated evidence.");
    } finally {
      setBusy(false);
    }
  }

  return <div className="space-y-4">
    <h1 className="text-2xl font-bold text-navy-900">{label("Simulated SMS reconciliation")}</h1>
    <p className="text-sm text-navy-700">Use synthetic incoming UPI messages only. A simulated match does not verify bank settlement.</p>
    <form className="space-y-3 rounded-xl bg-white p-4" onSubmit={(event) => {
      event.preventDefault();
      void act(async () => {
        await api.addSms(message, time ? new Date(time).toISOString() : new Date().toISOString());
        setMessage("");
      });
    }}>
      <label className="block">{label("Synthetic SMS")}
        <textarea required maxLength={600} value={message} onChange={(event) => setMessage(event.target.value)}
          placeholder="INR 250 credited via UPI Ref TEST-123456" className="mt-1 block w-full rounded border p-2" />
      </label>
      <label className="block">Received time (defaults to now)
        <input type="datetime-local" value={time} onChange={(event) => setTime(event.target.value)}
          className="ml-2 rounded border p-2" />
      </label>
      <button disabled={busy} className="min-h-11 rounded bg-navy-900 px-3 text-white">Add simulated SMS</button>
    </form>
    {error && <p role="alert" className="text-red-800">{error}</p>}
    {!items.length && <p>No simulated evidence yet.</p>}
    {items.map((item) => <article key={item.id} className="space-y-2 rounded-xl bg-white p-4">
      <h2 className="font-semibold">{item.reference} · {formatPaiseShort(item.amount_paise)}</h2>
      <p>{labels[item.status]} · {formatDateTime(item.received_at)}</p>
      {item.candidates.map((candidate) => <button type="button" key={candidate.payment_id} disabled={busy}
        onClick={() => void act(() => api.matchSms(item.id, candidate.payment_id))}
        className="mr-2 min-h-11 rounded border px-2">Simulate match · {formatDateTime(candidate.occurred_at)} · {candidate.transaction_id.slice(0, 8)}</button>)}
    </article>)}
  </div>;
}
