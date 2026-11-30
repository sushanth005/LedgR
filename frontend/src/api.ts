import type { InventoryItem, SmsEvidence, StockMovement } from "./types";
import type {
  Session, DashboardMetrics, Receipt, Customer, CustomerDetail,
  Product, Draft, Inquiry, Paginated, ApiError,
} from "./types";

class ApiClientError extends Error {
  status: number;
  code: string;
  constructor(status: number, code: string, message: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

async function request<T>(method: string, path: string, body?: unknown, headers?: Record<string, string>): Promise<T> {
  const opts: RequestInit = {
    method,
    credentials: "same-origin",
    headers: { "Content-Type": "application/json", ...headers },
  };
  if (body !== undefined) opts.body = JSON.stringify(body);
  const res = await fetch(path, opts);
  if (res.status === 204) return undefined as T;
  let data: unknown;
  try {
    data = await res.json();
  } catch {
    throw new ApiClientError(res.status, "invalid_response", "Unexpected server response.");
  }
  if (!res.ok) {
    const err = (data as ApiError).error;
    throw new ApiClientError(res.status, err?.code || "unknown", err?.message || "Request failed");
  }
  return data as T;
}

export const api = {
  // Auth
  createDemo: (sample_data = false) => request<Session>("POST", "/api/v1/auth/demo", { sample_data }),
  resetDemo: () => request<Session>("POST", "/api/v1/auth/demo/reset", { approval: "reset_demo" }),
  register: (data: { email: string; password: string; display_name: string; business_name: string; category: string; locale?: string }) =>
    request<Session>("POST", "/api/v1/auth/register", data),
  login: (email: string, password: string) =>
    request<Session>("POST", "/api/v1/auth/login", { email, password }),
  getSession: () => request<Session>("GET", "/api/v1/auth/session"),
  logout: () => request<void>("POST", "/api/v1/auth/logout"),

  updateProfile: (business_name: string, locale: string) =>
    request<Session>("PUT", "/api/v1/workspace/profile", { business_name, locale }),
  exportWorkspace: () => request<unknown>("GET", "/api/v1/workspace/export"),

  // Dashboard
  getDashboard: (from?: string, to?: string) => {
    const params = new URLSearchParams();
    if (from) params.set("from", from);
    if (to) params.set("to", to);
    const qs = params.toString();
    return request<DashboardMetrics>("GET", `/api/v1/dashboard${qs ? "?" + qs : ""}`);
  },

  // Transactions
  getTransactions: (params?: { from?: string; to?: string; method?: string; customer_id?: string; cursor?: string; limit?: number }) => {
    const sp = new URLSearchParams();
    if (params?.from) sp.set("from", params.from);
    if (params?.to) sp.set("to", params.to);
    if (params?.method) sp.set("method", params.method);
    if (params?.customer_id) sp.set("customer_id", params.customer_id);
    if (params?.cursor) sp.set("cursor", params.cursor);
    if (params?.limit) sp.set("limit", String(params.limit));
    const qs = sp.toString();
    return request<Paginated<Receipt>>("GET", `/api/v1/transactions${qs ? "?" + qs : ""}`);
  },
  getTransaction: (id: string) => request<Receipt>("GET", `/api/v1/transactions/${id}`),
  getSms: () => request<{ items: SmsEvidence[] }>("GET", "/api/v1/reconciliation/sms"),
  addSms: (message: string, received_at: string) =>
    request<SmsEvidence>("POST", "/api/v1/reconciliation/sms", { message, received_at }),
  matchSms: (id: string, payment_id: string) =>
    request<SmsEvidence>("POST", `/api/v1/reconciliation/sms/${id}/match`, { payment_id }),
  getInventory: (q = "") => request<{ items: InventoryItem[] }>("GET", `/api/v1/inventory${q ? "?q=" + encodeURIComponent(q) : ""}`),
  stockHistory: (id: string) => request<{ items: StockMovement[]; aliases: string[] }>("GET", `/api/v1/inventory/${id}/movements`),
  stockSettings: (id: string, low_threshold: number, purchase_price_paise: number | null, unit_price_paise: number | null) =>
    request<InventoryItem>("PUT", `/api/v1/inventory/${id}/settings`, { low_threshold, purchase_price_paise, unit_price_paise }),
  adjustStock: (id: string, delta: number, key: string) =>
    request<StockMovement>("POST", `/api/v1/inventory/${id}/movements`, { delta, approval: "adjust_stock" }, { "Idempotency-Key": key }),
  reverseTransaction: (id: string, key: string) =>
    request<Receipt>("POST", `/api/v1/transactions/${id}/reverse`, { approval: "reverse" }, { "Idempotency-Key": key }),

  // Customers
  getCustomers: (params?: { q?: string; cursor?: string; limit?: number }) => {
    const sp = new URLSearchParams();
    if (params?.q) sp.set("q", params.q);
    if (params?.cursor) sp.set("cursor", params.cursor);
    if (params?.limit) sp.set("limit", String(params.limit));
    const qs = sp.toString();
    return request<Paginated<Customer>>("GET", `/api/v1/customers${qs ? "?" + qs : ""}`);
  },
  addCustomerAlias: (id: string, alias: string) =>
    request("POST", `/api/v1/customers/${id}/aliases`, { alias, confirmed: true }),
  renameCustomer: (id: string, display_name: string) =>
    request<Customer>("PUT", `/api/v1/customers/${id}`, { display_name }),
  getCustomer: (id: string) => request<CustomerDetail>("GET", `/api/v1/customers/${id}`),
  createCustomer: (display_name: string) => request<Customer>("POST", "/api/v1/customers", { display_name }),

  // Products
  getProducts: (params?: { q?: string; limit?: number }) => {
    const sp = new URLSearchParams();
    if (params?.q) sp.set("q", params.q);
    if (params?.limit) sp.set("limit", String(params.limit));
    const qs = sp.toString();
    return request<{ items: Product[] }>("GET", `/api/v1/products${qs ? "?" + qs : ""}`);
  },
  createProduct: (data: { display_name: string; unit: "g" | "ml" | "count"; unit_price_paise?: number | null; aliases?: string[] }) =>
    request<Product & { aliases: string[] }>("POST", "/api/v1/products", data),

  // Drafts & Voice Intelligence
  createDraft: (transcript: string, locale?: string, selection?: { query_customer_id?: string; query_product_id?: string }) =>
    request<Draft | Inquiry>("POST", "/api/v1/drafts", { transcript, locale, ...selection }),
  getDraft: (id: string) => request<Draft>("GET", `/api/v1/drafts/${id}`),
  turnDraft: (
    id: string,
    revision: number,
    input: { transcript?: string; customer_id?: string; product_id?: string; new_customer_name?: string; replace?: boolean },
  ) => request<Draft | (Inquiry & { draft?: Draft })>("POST", `/api/v1/drafts/${id}/turns`, { revision, ...input }),
  cancelDraft: (id: string, revision: number) =>
    request<Draft>("POST", `/api/v1/drafts/${id}/cancel`, { revision }),
  confirmDraft: (
    id: string,
    revision: number,
    approval: { source: "button" | "transcript"; text?: string },
    idempotencyKey: string,
  ) => request<Receipt>("POST", `/api/v1/drafts/${id}/confirm`, { revision, approval }, { "Idempotency-Key": idempotencyKey }),
};

export { ApiClientError };
