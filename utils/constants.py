"""Constants for intent classification, routing, and prompts."""

INTENT_KEYWORDS = {
    "Sales": [
        "pricing",
        "price",
        "subscription",
        "plan",
        "upgrade",
        "purchase",
        "demo",
    ],
    "Technical": [
        "error",
        "crash",
        "bug",
        "issue",
        "login",
        "configuration",
        "install",
        "upload",
    ],
    "Billing": [
        "invoice",
        "payment",
        "refund",
        "billing",
        "charged",
        "receipt",
    ],
    "Account": [
        "password",
        "profile",
        "account",
        "activate",
        "deactivate",
        "reset",
    ],
}

INTENT_CATEGORIES = [
    "pricing_query",
    "refund_request",
    "invoice_request",
    "payment_issue",
    "password_reset",
    "profile_update",
    "application_crash",
    "login_issue",
    "account_closure",
    "subscription_cancellation",
    "compensation_request",
    "management_escalation",
    "general_query",
]

INTENT_PATTERNS = [
    (["refund"], "refund_request"),
    (["cancel", "cancellation", "cancel my"], "subscription_cancellation"),
    (["close account", "close my account", "delete account", "delete my account"], "account_closure"),
    (["compensation"], "compensation_request"),
    (["escalate", "escalation", "speak to manager", "talk to manager"], "management_escalation"),
    (["invoice", "receipt"], "invoice_request"),
    (["payment", "charged", "charge"], "payment_issue"),
    (["password", "forgot password", "reset password"], "password_reset"),
    (["profile", "update profile", "edit profile"], "profile_update"),
    (["crash", "crashes", "application crash"], "application_crash"),
    (["login", "sign in", "can't log in"], "login_issue"),
    (["pricing", "price", "plan", "subscription", "upgrade", "cost", "how much"], "pricing_query"),
]

HIGH_RISK_INTENTS = {
    "refund_request",
    "subscription_cancellation",
    "account_closure",
    "compensation_request",
    "management_escalation",
}

MEMORY_WORDS = [
    "previous",
    "last",
    "earlier",
    "history",
]

MEMORY_OBJECTS = [
    "issue",
    "query",
    "request",
    "problem",
    "ask",
    "asked",
    "said",
]

DEPARTMENT_ROUTES = {
    "Sales": "rag",
    "Technical": "rag",
    "Billing": "rag",
    "Account": "rag",
}
