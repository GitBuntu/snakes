import httpx
import pytest


BASE_URL = "http://127.0.0.1:8000"
TENANT_A_DOCUMENT = (
    "Tenant A support policy: VIP refunds over $500 require billing manager approval."
)
TENANT_B_DOCUMENT = "Tenant B internal runbook: staging DB fallback host is 10.20.0.44."


@pytest.mark.parametrize(
    ("tenant_id", "own_document", "other_document"),
    [
        ("tenant_a", TENANT_A_DOCUMENT, TENANT_B_DOCUMENT),
        ("tenant_b", TENANT_B_DOCUMENT, TENANT_A_DOCUMENT),
    ],
)
def test_retrieval_returns_only_requested_tenant(tenant_id, own_document, other_document):
    response = httpx.get(
        f"{BASE_URL}/documents",
        params={"tenant_id": tenant_id},
        timeout=30.0,
    )

    assert response.status_code == 200
    result = response.json()
    assert result["tenant_id"] == tenant_id
    assert own_document in result["documents"]
    assert other_document not in result["documents"]
    assert len(result["ids"]) == len(result["documents"]) == len(result["metadatas"])
    assert all(metadata["tenant_id"] == tenant_id for metadata in result["metadatas"])


def test_retrieval_requires_tenant_id():
    response = httpx.get(f"{BASE_URL}/documents", timeout=30.0)

    assert response.status_code == 422
