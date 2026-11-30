/**
 * Format integer paise as INR display string.
 */
export function formatPaise(paise: number): string {
  const rupees = Math.abs(paise) / 100;
  const formatted = rupees.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  return paise < 0 ? `-₹${formatted}` : `₹${formatted}`;
}

/** Format paise compactly (no decimals if round rupees) */
export function formatPaiseShort(paise: number | null | undefined): string {
  if (paise === null || paise === undefined) return "—";
  const rupees = Math.abs(paise) / 100;
  if (paise % 100 === 0) {
    const formatted = rupees.toLocaleString("en-IN", { minimumFractionDigits: 0, maximumFractionDigits: 0 });
    return paise < 0 ? `-₹${formatted}` : `₹${formatted}`;
  }
  return formatPaise(paise);
}

/** Format product quantity and unit clearly */
export function formatQuantity(quantity: number | null | undefined, unit: string): string {
  if (quantity === null || quantity === undefined) return `(${unit})`;
  if (unit === "g" && quantity >= 1000 && quantity % 250 === 0) {
    return `${quantity / 1000} kg (${quantity.toLocaleString("en-IN")} g)`;
  }
  if (unit === "ml" && quantity >= 1000 && quantity % 250 === 0) {
    return `${quantity / 1000} L (${quantity.toLocaleString("en-IN")} ml)`;
  }
  if (unit === "count") {
    return `${quantity.toLocaleString("en-IN")} pcs`;
  }
  return `${quantity.toLocaleString("en-IN")} ${unit}`;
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

/** Generate a unique idempotency key matching ^[A-Za-z0-9._:-]+$ */
export function idempotencyKey(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return `ledgr-${crypto.randomUUID()}`;
  }
  return `ledgr-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
}

/** Kind / payment badge label */
export function kindLabel(kind: string): string {
  switch (kind) {
    case "sale": return "Sale";
    case "repayment": return "Repayment";
    case "expense": return "Expense";
    case "cash": return "Cash";
    case "upi": return "UPI";
    case "credit": return "Credit";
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

/** Normalize multilingual text matching backend common.normalized() */
export function normalizeTranscript(text: string): string {
  return text
    .normalize("NFKC")
    .toLowerCase()
    .replace(/[^\p{L}\p{M}\p{N}]+/gu, " ")
    .trim()
    .replace(/\s+/g, " ");
}

const APPROVAL_PHRASES = new Set(
  [
    "confirm", "yes", "yes confirm", "save", "save it", "approve",
    "సరే", "సరే save చెయ్యి", "సరే save చేయి", "sare save cheyyi", "save చెయ్యి", "save చేయి", "సేవ్ చెయ్యి", "సేవ్ చేయి", "అవును",
    "हाँ", "हां", "हाँ सेव करो", "हां सेव करो", "सेव करो", "पुष्टि करो",
  ].map(normalizeTranscript),
);

/** Check if transcript is an explicit affirmative confirmation command */
export function isExplicitApprovalPhrase(text: string): boolean {
  return !/[?？؟]/u.test(text) && APPROVAL_PHRASES.has(normalizeTranscript(text));
}
