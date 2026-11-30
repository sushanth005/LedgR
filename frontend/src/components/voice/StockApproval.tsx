import { useState } from "react";
import { api } from "@/api";
import { useWorkspace } from "@/contexts/WorkspaceContext";
import { formatQuantity, idempotencyKey } from "@/lib/utils";
import type { Product } from "@/types";

export function StockApproval({ product, delta, onSaved }: { product: Product; delta: number; onSaved?: () => void }) {
  const { triggerRefresh } = useWorkspace();
  const [key] = useState(idempotencyKey);
  const [state, setState] = useState<"ready" | "saving" | "saved">("ready");
  const [error, setError] = useState("");

  async function confirm() {
    setState("saving");
    setError("");
    try {
      await api.adjustStock(product.id, delta, key);
      setState("saved");
      triggerRefresh();
      onSaved?.();
    } catch (failure) {
      setState("ready");
      setError(failure instanceof Error ? failure.message : "Could not save the stock adjustment.");
    }
  }

  return <div className="space-y-2 rounded border border-amber-300 bg-amber-50 p-3">
    <p>{delta < 0 ? "Remove" : "Add"} {formatQuantity(Math.abs(delta), product.unit)} · {product.display_name}</p>
    {state === "saved" ? <p role="status">Stock updated.</p> :
      <button type="button" disabled={state === "saving"} onClick={confirm}
        className="min-h-11 rounded bg-navy-900 px-3 text-white disabled:opacity-50">Confirm stock change</button>}
    {error && <p role="alert">{error}</p>}
  </div>;
}
