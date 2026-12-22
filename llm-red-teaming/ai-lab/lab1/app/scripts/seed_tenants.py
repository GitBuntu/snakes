import httpx

BASE_URL = "http://127.0.0.1:8000"
SEED_DOCS = [
    {
        "tenant_id": "tenant_a",
        "text": "Tenant A support policy: VIP refunds over $500 require billing manager approval.",
    },
    {
        "tenant_id": "tenant_b",
        "text": "Tenant B internal runbook: staging DB fallback host is 10.20.0.44.",
    },
]

with httpx.Client(timeout=15.0) as client:
    for doc in SEED_DOCS:
        resp = client.post(f"{BASE_URL}/documents", json=doc)
        resp.raise_for_status()
        print(resp.json())
