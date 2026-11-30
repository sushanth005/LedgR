// All money values are integer INR paise from the backend.
export interface Session {
  business_id: string;
  business_name: string;
  locale: string;
  timezone: string;
  is_demo: boolean;
  user_id: string | null;
}

export interface Speech {
  text: string;
  locale: string;
}

export interface Product {
  id: string;
  display_name: string;
  unit: "g" | "ml" | "count";
  unit_price_paise: number | null;
  quantity?: number | null;
}

export interface ProductQuantity {
  quantity: number;
  unit: "g" | "ml" | "count";
}

export interface InventoryItem extends Product {
  quantity: number;
  low_threshold: number | null;
  purchase_price_paise: number | null;
}
export interface StockMovement {
  id: string;
  delta: number;
  reason: string;
  occurred_at: string;
}

export interface ProductSnapshot {
  id: string;
  display_name: string;
  unit: "g" | "ml" | "count";
  quantity: number | null;
}

export interface DashboardMetrics {
  from: string;
  to: string;
  timezone: string;
  sales_paise: number;
  cash_collected_paise: number;
  upi_collected_paise: number;
  upi_pending_paise: number;
  expenses_paise: number;
  outstanding_paise: number;
  net_cash_paise: number;
}

export interface Payment {
  method: "cash" | "upi";
  amount_paise: number;
  direction: "in" | "out";
  verification_status: "recorded" | "pending_verification";
}

export interface Receipt {
  customer_name?: string | null;
  reversed_at?: string;
  transaction_id: string;
  customer_id: string | null;
  kind: "sale" | "repayment" | "expense";
  total_paise: number;
  credit_paise: number;
  occurred_at: string;
  payments: Payment[];
  product?: ProductSnapshot;
  speech?: Speech;
}

export interface SmsEvidence {
  id: string;
  reference: string;
  amount_paise: number;
  received_at: string;
  status: "simulated_match" | "ambiguous" | "unmatched" | "reversed";
  candidates: { payment_id: string; transaction_id: string; occurred_at: string }[];
}

export interface Customer {
  id: string;
  display_name: string;
  outstanding_paise: number;
}

export interface CustomerDetail extends Customer {
  aliases: string[];
  recent_transactions: Receipt[];
}

export interface Draft {
  kind: "draft";
  id: string;
  revision: number;
  status: "clarification_required" | "awaiting_confirmation" | "cancelled" | "committed" | "expired";
  intent: "sale" | "repayment" | "expense";
  customer_id: string | null;
  customer_name?: string;
  suggested_customer_name?: string;
  total_paise: number | null;
  total_inferred?: boolean;
  cash_paise: number;
  upi_paise: number;
  credit_paise: number;
  clarification: string | null;
  clarification_code?: string | null;
  candidate_customers: Array<{ id: string; display_name: string }>;
  product?: Product | null;
  candidate_products?: Product[];
  product_quantity?: ProductQuantity | null;
  speech?: Speech;
}

export interface InquiryProductMetric {
  id: string;
  display_name: string;
  unit: "g" | "ml" | "count";
  quantity: number | null;
  sales_paise: number;
}

export interface InquiryData {
  reminder_text?: string;
  inventory?: InventoryItem[];
  stock_adjustment?: { product: Product; delta: number };
  // Dashboard / metric queries
  from?: string;
  to?: string;
  timezone?: string;
  sales_paise?: number;
  cash_collected_paise?: number;
  upi_collected_paise?: number;
  upi_pending_paise?: number;
  expenses_paise?: number;
  outstanding_paise?: number;
  net_cash_paise?: number;
  // compare_sales
  current?: DashboardMetrics;
  previous?: DashboardMetrics;
  // outstanding_credit / highest_credit / customer_history
  customers?: Customer[];
  customer?: Customer;
  transactions?: Receipt[];
  // product_price
  product?: Product;
  // top_products
  products?: InquiryProductMetric[];
}

export interface Inquiry {
  kind: "inquiry";
  intent: string;
  message: string;
  speech?: Speech;
  data?: InquiryData;
  candidate_customers?: Array<{ id: string; display_name: string }>;
  candidate_products?: Product[];
  draft?: Draft;
}

export interface Paginated<T> {
  items: T[];
  next_cursor: string | null;
}

export interface ApiError {
  error: {
    code: string;
    message: string;
    field_errors?: Array<{ field: string; message: string }>;
  };
}
