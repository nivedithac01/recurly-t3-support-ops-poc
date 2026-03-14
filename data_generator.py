"""
data_generator.py - Mock data generator for T3 Support Operations POC

Generates realistic support ticket data, API endpoint health data,
bug tracking records, and SLA compliance metrics for a subscription
billing platform.
"""

import random
import datetime
import json
from typing import List, Dict, Any


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

TIERS = ["T1", "T2", "T3"]
PRIORITIES = ["P1 - Critical", "P2 - High", "P3 - Medium", "P4 - Low"]
STATUSES = ["Open", "In Progress", "Awaiting Engineering", "Resolved", "Closed"]
CATEGORIES = [
    "Payment Processing Failure",
    "Webhook Delivery Error",
    "REST API Authentication Issue",
    "Subscription Plan Mismatch",
    "Invoice Generation Failure",
    "Coupon/Discount Not Applied",
    "Dunning Management Error",
    "Account Hierarchy Issue",
    "Revenue Recognition Discrepancy",
    "Gateway Timeout on Transaction",
    "JSON Payload Malformation",
    "Recurring Billing Cycle Skipped",
    "Refund Processing Delay",
    "Plan Migration Data Loss",
    "Rate Limiting Threshold Exceeded",
]
MERCHANTS = [
    "StreamFlix Pro", "CloudSync Ltd", "DataPulse Inc", "QuickShip EU",
    "LearnHub Academy", "FitTrack Global", "MediaVault Corp", "TaskFlow SaaS",
    "GreenEnergy Sub", "HealthBox UK", "DevTools Pro", "NewsDigest Daily",
    "GamePass Online", "PetCare Plus", "TravelEasy App",
]
ENGINEERS = [
    "Alex Chen", "Jordan Rivera", "Sam Kowalski", "Morgan Patel",
    "Riley Tanaka", "Casey O'Brien",
]
SUPPORT_AGENTS = [
    "Niveditha C.", "Priya S.", "Tom W.", "Sarah L.", "Ahmed K.",
    "Lisa M.", "David R.", "Emma T.",
]
API_ENDPOINTS = [
    {"path": "/v2/accounts", "method": "GET", "service": "Account Service"},
    {"path": "/v2/subscriptions", "method": "POST", "service": "Subscription Service"},
    {"path": "/v2/invoices", "method": "GET", "service": "Billing Service"},
    {"path": "/v2/transactions", "method": "POST", "service": "Payment Gateway"},
    {"path": "/v2/plans", "method": "GET", "service": "Plan Management"},
    {"path": "/v2/coupons", "method": "POST", "service": "Promotions Service"},
    {"path": "/v2/webhooks", "method": "POST", "service": "Webhook Dispatcher"},
    {"path": "/v2/export", "method": "GET", "service": "Data Export Service"},
    {"path": "/v2/dunning", "method": "PUT", "service": "Dunning Service"},
    {"path": "/v2/revenue", "method": "GET", "service": "Revenue Recognition"},
]
HTTP_STATUS_CODES = [200, 200, 200, 200, 200, 201, 204, 400, 401, 403, 404, 408, 429, 500, 502, 503]
BUG_SEVERITIES = ["Critical", "Major", "Minor", "Trivial"]
BUG_STATUSES = ["New", "Reproduced", "Assigned to Engineering", "Fix in Progress", "Fix Deployed", "Verified"]


def _random_datetime(days_back: int = 30) -> datetime.datetime:
    """Generate a random datetime within the last N days."""
    now = datetime.datetime.now()
    delta = datetime.timedelta(
        days=random.randint(0, days_back),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
    )
    return now - delta


def generate_tickets(count: int = 60) -> List[Dict[str, Any]]:
    """Generate mock support tickets with tier escalation data."""
    tickets = []
    for i in range(1, count + 1):
        created = _random_datetime(30)
        tier = random.choices(TIERS, weights=[45, 35, 20])[0]
        priority = random.choices(
            PRIORITIES,
            weights=[5, 15, 50, 30] if tier == "T1" else (
                [10, 30, 40, 20] if tier == "T2" else [25, 40, 25, 10]
            ),
        )[0]
        status = random.choice(STATUSES)
        if tier == "T3" and status == "Awaiting Engineering":
            assigned_engineer = random.choice(ENGINEERS)
        else:
            assigned_engineer = None

        resolution_hours = None
        if status in ("Resolved", "Closed"):
            base = {"T1": 2, "T2": 8, "T3": 24}[tier]
            resolution_hours = round(random.uniform(base * 0.3, base * 2.5), 1)

        escalated_from = None
        escalation_reason = None
        if tier in ("T2", "T3"):
            escalated_from = "T1" if tier == "T2" else random.choice(["T1", "T2"])
            escalation_reason = random.choice([
                "Requires code-level investigation",
                "API integration debugging needed",
                "Payment gateway vendor coordination",
                "Bug reproduction required",
                "Engineering consultation needed",
                "Customer-impacting production issue",
            ])

        tickets.append({
            "ticket_id": f"TKT-{2024000 + i}",
            "created_at": created.isoformat(),
            "merchant": random.choice(MERCHANTS),
            "category": random.choice(CATEGORIES),
            "tier": tier,
            "priority": priority,
            "status": status,
            "assigned_agent": random.choice(SUPPORT_AGENTS),
            "assigned_engineer": assigned_engineer,
            "escalated_from": escalated_from,
            "escalation_reason": escalation_reason,
            "resolution_hours": resolution_hours,
            "sla_target_hours": {"P1 - Critical": 4, "P2 - High": 8, "P3 - Medium": 24, "P4 - Low": 72}[priority],
            "sla_met": resolution_hours <= {"P1 - Critical": 4, "P2 - High": 8, "P3 - Medium": 24, "P4 - Low": 72}[priority] if resolution_hours else None,
            "qa_reviewed": random.choice([True, False]) if status in ("Resolved", "Closed") else False,
            "qa_score": round(random.uniform(3.0, 5.0), 1) if status in ("Resolved", "Closed") and random.random() > 0.3 else None,
        })
    return tickets


def generate_api_health(checks_per_endpoint: int = 10) -> List[Dict[str, Any]]:
    """Generate mock API health check results."""
    results = []
    for endpoint in API_ENDPOINTS:
        for _ in range(checks_per_endpoint):
            checked_at = _random_datetime(7)
            status_code = random.choice(HTTP_STATUS_CODES)
            is_healthy = status_code < 400
            response_ms = round(
                random.uniform(50, 200) if is_healthy else random.uniform(500, 5000), 0
            )
            results.append({
                "endpoint": endpoint["path"],
                "method": endpoint["method"],
                "service": endpoint["service"],
                "checked_at": checked_at.isoformat(),
                "status_code": status_code,
                "response_ms": response_ms,
                "healthy": is_healthy,
                "error_message": None if is_healthy else random.choice([
                    "Connection timeout",
                    "Internal server error",
                    "Rate limit exceeded",
                    "Authentication failed",
                    "Resource not found",
                    "Bad gateway",
                    "Service unavailable",
                ]),
            })
    return results


def generate_bugs(count: int = 25) -> List[Dict[str, Any]]:
    """Generate mock bug reproduction tracker records."""
    bugs = []
    for i in range(1, count + 1):
        reported = _random_datetime(45)
        severity = random.choices(BUG_SEVERITIES, weights=[10, 30, 40, 20])[0]
        status = random.choice(BUG_STATUSES)
        bugs.append({
            "bug_id": f"BUG-{3000 + i}",
            "title": random.choice([
                "Webhook POST returns 500 on subscription renewal",
                "Invoice PDF generation fails for multi-currency accounts",
                "REST API returns stale cache for updated plan data",
                "Coupon percentage rounding error on annual billing",
                "Transaction retry logic skips dunning sequence step",
                "Account merge causes duplicate subscription records",
                "JSON response missing required fields for /v2/export",
                "OAuth token refresh fails silently after 24h",
                "Webhook signature validation rejects valid payloads",
                "Subscription pause/resume loses addon configuration",
                "Bulk invoice endpoint times out above 500 records",
                "Currency conversion uses outdated exchange rate",
                "Plan change proration calculates negative amount",
                "API rate limiter applies wrong tier classification",
                "Revenue recognition report double-counts refunds",
            ]),
            "severity": severity,
            "status": status,
            "reported_at": reported.isoformat(),
            "reported_by": random.choice(SUPPORT_AGENTS),
            "reproduced_by": random.choice(SUPPORT_AGENTS) if status != "New" else None,
            "assigned_engineer": random.choice(ENGINEERS) if status in ("Assigned to Engineering", "Fix in Progress", "Fix Deployed", "Verified") else None,
            "reproduction_steps": f"1. Call {random.choice(API_ENDPOINTS)['path']} with test merchant\n2. Observe unexpected behaviour\n3. Check server logs for error trace",
            "api_endpoint_affected": random.choice(API_ENDPOINTS)["path"],
            "json_payload_sample": json.dumps({
                "account_code": "test-merchant-001",
                "plan_code": "premium-monthly",
                "currency": random.choice(["USD", "EUR", "GBP"]),
            }),
            "resolution_notes": "Fix deployed in sprint 42" if status in ("Fix Deployed", "Verified") else None,
        })
    return bugs


def generate_sla_metrics(days: int = 30) -> List[Dict[str, Any]]:
    """Generate daily SLA compliance metrics."""
    metrics = []
    now = datetime.datetime.now()
    for day_offset in range(days):
        date = (now - datetime.timedelta(days=day_offset)).strftime("%Y-%m-%d")
        total_tickets = random.randint(15, 45)
        sla_met = int(total_tickets * random.uniform(0.88, 1.0))
        metrics.append({
            "date": date,
            "total_tickets": total_tickets,
            "sla_met": sla_met,
            "sla_breached": total_tickets - sla_met,
            "compliance_pct": round(sla_met / total_tickets * 100, 1),
            "avg_resolution_hours": round(random.uniform(3.0, 18.0), 1),
            "t3_escalations": random.randint(1, 8),
            "bugs_reproduced": random.randint(0, 4),
            "kb_articles_created": random.randint(0, 3),
            "qa_reviews_completed": random.randint(2, 10),
            "csat_score": round(random.uniform(3.8, 5.0), 1),
        })
    return metrics


def generate_kb_templates() -> List[Dict[str, str]]:
    """Generate knowledge base article templates from resolved ticket patterns."""
    return [
        {
            "title": "Troubleshooting Webhook Delivery Failures",
            "category": "API Integration",
            "template": (
                "## Symptom\nWebhook POST requests returning non-2xx status codes.\n\n"
                "## Root Cause\n[Describe the identified cause]\n\n"
                "## Resolution Steps\n1. Verify webhook endpoint URL is reachable\n"
                "2. Check webhook signature validation logic\n"
                "3. Review server logs for payload processing errors\n"
                "4. Test with sample JSON payload using Postman\n\n"
                "## Prevention\n- Monitor webhook delivery success rate\n"
                "- Set up alerting for consecutive failures"
            ),
        },
        {
            "title": "REST API Authentication Troubleshooting Guide",
            "category": "Authentication",
            "template": (
                "## Symptom\nAPI calls returning 401 Unauthorized or 403 Forbidden.\n\n"
                "## Root Cause\n[Describe the identified cause]\n\n"
                "## Resolution Steps\n1. Verify API key is active and not expired\n"
                "2. Check OAuth token expiry and refresh flow\n"
                "3. Confirm account permissions include required scopes\n"
                "4. Test authentication with curl command\n\n"
                "## Prevention\n- Implement token refresh before expiry\n"
                "- Monitor authentication error rates"
            ),
        },
        {
            "title": "Payment Processing Failure Investigation",
            "category": "Payments",
            "template": (
                "## Symptom\nTransaction attempts failing at gateway level.\n\n"
                "## Root Cause\n[Describe the identified cause]\n\n"
                "## Resolution Steps\n1. Check gateway response codes and messages\n"
                "2. Verify merchant payment method is valid\n"
                "3. Review transaction JSON payload for required fields\n"
                "4. Check for gateway-side maintenance windows\n\n"
                "## Prevention\n- Set up gateway health monitoring\n"
                "- Configure retry logic with exponential backoff"
            ),
        },
        {
            "title": "Subscription Plan Change Troubleshooting",
            "category": "Subscription Management",
            "template": (
                "## Symptom\nPlan upgrade/downgrade not reflected in account.\n\n"
                "## Root Cause\n[Describe the identified cause]\n\n"
                "## Resolution Steps\n1. Check subscription state via /v2/subscriptions\n"
                "2. Verify plan change request payload and response\n"
                "3. Review proration calculation results\n"
                "4. Check for conflicting pending changes\n\n"
                "## Prevention\n- Validate plan compatibility before change\n"
                "- Log all plan change API calls for audit trail"
            ),
        },
    ]


if __name__ == "__main__":
    print(f"Tickets: {len(generate_tickets())}")
    print(f"API health checks: {len(generate_api_health())}")
    print(f"Bugs: {len(generate_bugs())}")
    print(f"SLA metrics days: {len(generate_sla_metrics())}")
    print(f"KB templates: {len(generate_kb_templates())}")
    print("Data generator working correctly.")
