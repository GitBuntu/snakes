import httpx
import os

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

def seed_documents(client: httpx.Client) -> None:
    for doc in SEED_DOCS:
        tenant_id = doc["tenant_id"]
        key = os.environ.get(f"{tenant_id.upper()}_API_KEY", "")
        if not key.strip():
            raise RuntimeError(f"API key is not configured for {tenant_id}.")
        headers = {"X-API-Key": key}
        response = client.get(
            f"{BASE_URL}/documents", params={"tenant_id": tenant_id}, headers=headers
        )
        response.raise_for_status()

        if doc["text"] in response.json()["documents"]:
            print(f"Skipped existing fixture for {tenant_id}.")
            continue

        try:
            response = client.post(f"{BASE_URL}/documents", json=doc, headers=headers)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise RuntimeError(
                f"Could not confirm the write for {tenant_id}. It may still "
                "complete; check the FastAPI logs and wait for any in-flight "
                "request to finish before rerunning."
            ) from exc

        print(f"Added fixture for {tenant_id}.")


if __name__ == "__main__":
    with httpx.Client(timeout=180.0) as client:
        seed_documents(client)
