// All money values are integer INR paise from the backend.
export interface Session {
  business_id: string;
  business_name: string;
  locale: string;
  timezone: string;
  is_demo: boolean;
  user_id: string | null;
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
  transaction_id: string;
  customer_id: string | null;
  kind: "sale" | "repayment" | "expense";
  total_paise: number;
  credit_paise: number;
  occurred_at: string;
  payments: Payment[];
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
  intent: string;
  customer_id: string | null;
  customer_name?: string;
  total_paise: number;
  cash_paise: number;
  upi_paise: number;
  credit_paise: number;
  clarification: string | null;
  candidate_customers: Array<{ id: string; display_name: string }>;
}

export interface Inquiry {
  kind: "inquiry";
  intent: string;
  message: string;
  data?: DashboardMetrics;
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
