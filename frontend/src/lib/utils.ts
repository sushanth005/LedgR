/**
 * Format integer paise as INR display string.
 */
export function formatPaise(paise: number): string {
  const rupees = Math.abs(paise) / 100;
  const formatted = rupees.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  return paise < 0 ? `-₹${formatted}` : `₹${formatted}`;
}

/** Format paise compactly (no decimals if round rupees) */
export function formatPaiseShort(paise: number): string {
  const rupees = Math.abs(paise) / 100;
  if (paise % 100 === 0) {
    const formatted = rupees.toLocaleString("en-IN", { minimumFractionDigits: 0, maximumFractionDigits: 0 });
    return paise < 0 ? `-₹${formatted}` : `₹${formatted}`;
  }
  return formatPaise(paise);
}

/** Format ISO timestamp to local time */
export function formatTime(iso: string): string {
  const d = new Date(iso);
  return d.toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit", hour12: true });
}

/** Format ISO timestamp to local date */
export function formatDate(iso: string): string {
  const d = new Date(iso);
  return d.toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });
}

/** Format ISO timestamp to date + time */
export function formatDateTime(iso: string): string {
  const d = new Date(iso);
  return d.toLocaleDateString("en-IN", {
    day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", hour12: true,
  });
}

/** Relative date label (Today, Yesterday, or formatted date) */
export function relativeDate(iso: string): string {
  const d = new Date(iso);
  const now = new Date();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const target = new Date(d.getFullYear(), d.getMonth(), d.getDate());
  const diff = (today.getTime() - target.getTime()) / 86400000;
  if (diff === 0) return "Today";
  if (diff === 1) return "Yesterday";
  return formatDate(iso);
}

/** Generate a unique idempotency key */
export function idempotencyKey(): string {
  return `${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
}

/** Kind badge label */
export function kindLabel(kind: string): string {
  switch (kind) {
    case "sale": return "Sale";
    case "repayment": return "Repayment";
    case "expense": return "Expense";
    default: return kind;
  }
}

/** Kind badge color classes */
export function kindColor(kind: string): string {
  switch (kind) {
    case "sale": return "bg-emerald-100 text-emerald-800";
    case "repayment": return "bg-blue-100 text-blue-800";
    case "expense": return "bg-amber-100 text-amber-800";
    default: return "bg-gray-100 text-gray-800";
  }
}
