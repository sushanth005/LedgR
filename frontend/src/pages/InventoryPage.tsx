import { useInterfaceLanguage } from "@/lib/interfaceLanguage";
import { useState } from "react";
import { api } from "@/api";
import { useWorkspace } from "@/contexts/WorkspaceContext";
import { useApi } from "@/hooks/useApi";
import { StockApproval } from "@/components/voice/StockApproval";
import { formatDateTime, formatPaiseShort, formatQuantity } from "@/lib/utils";
import type { InventoryItem, StockMovement } from "@/types";

const control = "min-h-11 rounded border border-navy-200 px-2";
const action = "min-h-11 rounded bg-navy-900 px-3 text-white disabled:opacity-50";

function priceScale(unit: InventoryItem["unit"]) {
  return unit === "count" ? { factor: 1, label: "item" }
    : { factor: 1000, label: unit === "g" ? "kg" : "L" };
}

function InventoryDetail({ item, onChange }: { item: InventoryItem; onChange: () => void }) {
  const { refreshVersion } = useWorkspace();
  const [error, setError] = useState("");
  const [preview, setPreview] = useState<{ delta: number; revision: number } | null>(null);
  const activity = useApi(() => api.stockHistory(item.id), [item.id, refreshVersion]);
  const [busy, setBusy] = useState(false);
  const { factor, label } = priceScale(item.unit);
  const inputStep = factor / 100;
  function price(value: FormDataEntryValue | null) {
    if (!value) return null;
    const [, whole, fraction = ""] = /^([0-9]+)(?:\.([0-9]{1,2}))?$/.exec(String(value)) ?? [];
    const basePaise = (Number(whole) * 100 + Number(fraction.padEnd(2, "0"))) / factor;
    if (!Number.isSafeInteger(basePaise) || basePaise <= 0) {
      throw new Error(`Enter a positive price in multiples of ₹${inputStep} per ${label}.`);
    }
    return basePaise;
  }

  return <div className="space-y-3 border-t pt-3">
    <form className="grid gap-2 sm:grid-cols-2" onSubmit={async (event) => {
      event.preventDefault();
      const form = new FormData(event.currentTarget);
      setError("");
      setBusy(true);
      try {
        await api.stockSettings(item.id, Number(form.get("threshold")), price(form.get("purchase")), price(form.get("selling")));
        onChange();
      } catch (failure) {
        setError(failure instanceof Error ? failure.message : "Could not save settings.");
      } finally {
        setBusy(false);
      }
    }}>
      <label className="grid">Low-stock threshold ({item.unit})<input className={control} name="threshold" type="number" required
        min={0} max={1000000000} defaultValue={item.low_threshold ?? 0} /></label>
      <label className="grid">Purchase price (₹ per {label})<input className={control} name="purchase"
        type="number" min={inputStep} step={inputStep} defaultValue={item.purchase_price_paise ? item.purchase_price_paise * inputStep : undefined} /></label>
      <label className="grid">Selling price (₹ per {label})<input className={control} name="selling"
        type="number" min={inputStep} step={inputStep} defaultValue={item.unit_price_paise ? item.unit_price_paise * inputStep : undefined} /></label>
      <button disabled={busy} className={action}>{item.low_threshold === null ? "Enable stock tracking" : "Save inventory settings"}</button>
    </form>
    {item.low_threshold !== null && <form className="flex flex-wrap items-end gap-2" onSubmit={(event) => {
      event.preventDefault();
      const delta = Number(new FormData(event.currentTarget).get("delta"));
      if (delta) setPreview((previous) => ({ delta, revision: (previous?.revision ?? 0) + 1 }));
    }}>
      <label className="grid">Stock change ({item.unit}, add or subtract)<input className={control} name="delta"
        required type="number" min={-1000000000} max={1000000000} /></label>
      <button className={action}>Review stock change</button>
    </form>}
    {preview && <StockApproval key={preview.revision} product={item} delta={preview.delta} />}
    {error && <p role="alert">{error}</p>}
    {activity.error && <p role="alert">{activity.error}</p>}
    {!!activity.data?.aliases.length && <p>Aliases: {activity.data.aliases.join(", ")}</p>}
    <h3 className="font-semibold">Stock movements</h3>
    {!activity.data?.items.length && <p>No stock movements yet.</p>}
    <ul>{activity.data?.items.map((record: StockMovement) => <li key={record.id}>
      {formatDateTime(record.occurred_at)} · {record.reason} · {record.delta > 0 ? "+" : ""}{record.delta} {item.unit}
    </li>)}</ul>
  </div>;
}

export function InventoryPage() {
  const { label } = useInterfaceLanguage();
  const { refreshVersion, openVoice } = useWorkspace();
  const [search, setSearch] = useState("");
  const [query, setQuery] = useState("");
  const inventory = useApi(() => api.getInventory(query), [refreshVersion, query]);
  const [openId, setOpenId] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  return <div className="space-y-4">
    <h1 className="text-2xl font-bold text-navy-900">{label("Inventory")}</h1>
    <button type="button" className={action} onClick={() => openVoice("Add stock ")}>{label("Adjust stock by voice")}</button>
    <form className="grid gap-2 rounded-xl bg-white p-4 sm:grid-cols-2" onSubmit={async (event) => {
      event.preventDefault();
      const element = event.currentTarget;
      const form = new FormData(element);
      setError("");
      setBusy(true);
      try {
        const item = await api.createProduct({
          display_name: String(form.get("name")),
          unit: form.get("unit") as InventoryItem["unit"],
          aliases: String(form.get("aliases")).split(",").map((value) => value.trim()).filter(Boolean),
        });
        element.reset();
        setOpenId(item.id);
        setSearch("");
        setQuery("");
        if (!query) inventory.refetch();
      } catch (failure) {
        setError(failure instanceof Error ? failure.message : "Could not add the product.");
      } finally {
        setBusy(false);
      }
    }}>
      <label className="grid">{label("Product name")}<input name="name" className={control} required maxLength={100} /></label>
      <label className="grid">{label("Stock unit")}<select className={control} name="unit">
        <option value="g">Grams</option><option value="ml">Millilitres</option><option value="count">Items</option>
      </select></label>
      <label className="grid">Aliases (comma-separated)<input name="aliases" className={control} /></label>
      <button className={action} disabled={busy}>{label("Add product")}</button>
    </form>
    <form role="search" className="flex flex-wrap items-end gap-2" onSubmit={(event) => {
      event.preventDefault();
      setQuery(search.trim());
    }}>
      <label className="grid min-w-0 flex-1">{label("Search inventory")}
        <input type="search" className={`${control} min-w-0 w-full bg-white`} maxLength={100} value={search}
          onChange={(event) => { setSearch(event.target.value); if (!event.target.value) setQuery(""); }} />
      </label>
      <button type="submit" className={action}>{label("Search inventory")}</button>
    </form>
    {!inventory.loading && inventory.data?.items.length === 0 && <p>{label("No matching products")}</p>}
    {(error || inventory.error) && <p role="alert">{error || inventory.error}</p>}
    {inventory.loading && <p>Loading inventory…</p>}
    {inventory.data?.items.map((item) => <article key={item.id} className="space-y-2 rounded-xl bg-white p-4">
      <button type="button" onClick={() => setOpenId(openId === item.id ? null : item.id)}
        aria-expanded={openId === item.id} className="min-h-11 w-full text-left font-semibold">{item.display_name}</button>
      <p>{item.low_threshold === null ? "Stock tracking off" : formatQuantity(item.quantity, item.unit)}
        {item.low_threshold !== null && item.quantity <= item.low_threshold && " · Low stock"}</p>
      {item.unit_price_paise && <p>Selling price {formatPaiseShort(item.unit_price_paise * priceScale(item.unit).factor)} per {priceScale(item.unit).label}</p>}
      {openId === item.id && <InventoryDetail item={item} onChange={inventory.refetch} />}
    </article>)}
  </div>;
}
