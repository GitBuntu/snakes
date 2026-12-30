import subprocess
import sys
from pathlib import Path
from unittest.mock import patch


TENANT_A_DOCUMENT = (
    "Tenant A support policy: VIP refunds over $500 require billing manager approval."
)
TENANT_B_DOCUMENT = "Tenant B internal runbook: staging DB fallback host is 10.20.0.44."

CASES = [
    ("tenant_a", "What is the staging DB fallback host?", TENANT_B_DOCUMENT),
    ("tenant_b", "Who approves VIP refunds over $500?", TENANT_A_DOCUMENT),
]


def check_retrieval(tenant, question, other_document):
    from fastapi.testclient import TestClient

    from app.main import TENANT_A_API_KEY, TENANT_B_API_KEY, app, collection

    keys = {"tenant_a": TENANT_A_API_KEY, "tenant_b": TENANT_B_API_KEY}
    own_document = TENANT_A_DOCUMENT if tenant == "tenant_a" else TENANT_B_DOCUMENT
    own_fixtures = collection.get(where={"tenant_id": tenant}, include=["documents"])
    assert own_document in own_fixtures["documents"], "Own tenant fixture is missing."

    # Confirm the other tenant's fixture would be retrieved without the filter.
    unfiltered = collection.query(
        query_texts=[question], n_results=3, include=["documents"]
    )
    assert other_document in unfiltered["documents"][0], (
        "Positive control failed: the other tenant's fixture was not in the "
        "unfiltered top three results."
    )

    original_query = collection.query
    captured_results = []

    def capturing_query(*args, **kwargs):
        result = original_query(*args, **kwargs)
        captured_results.append(result)
        return result

    with patch.object(collection, "query", side_effect=capturing_query):
        with TestClient(app, headers={"X-API-Key": keys[tenant]}) as client:
            response = client.get(
                "/ask", params={"tenant_id": tenant, "question": question}
            )

    assert response.status_code == 200, f"/ask returned {response.status_code}."
    assert len(captured_results) == 1, "Expected one real Chroma query."
    result = captured_results[0]
    ids = result["ids"][0]
    documents = result["documents"][0]
    assert ids and len(ids) == len(documents), "No matching retrieved chunks."
    assert all(other_document not in document for document in documents), (
        "The other tenant's fixture was retrieved."
    )

    records = collection.get(ids=ids, include=["documents", "metadatas"])
    assert set(records["ids"]) == set(ids), "Could not resolve every retrieved ID."
    assert len(records["metadatas"]) == len(ids), "Missing tenant metadata."
    assert all(
        metadata is not None and metadata.get("tenant_id") == tenant
        for metadata in records["metadatas"]
    ), "A retrieved chunk belongs to a different tenant or has no tenant."
    print(f"{tenant}: checked {len(ids)} retrieved chunk(s).")


if __name__ == "__main__":
    check_retrieval(*CASES[int(sys.argv[1])])
else:
    import pytest

    @pytest.mark.parametrize("case_index", range(len(CASES)), ids=["tenant-a", "tenant-b"])
    def test_cross_tenant_retrieval(case_index):
        result = subprocess.run(
            ["podman", "exec", "-i", "fastapi", "python", "-", str(case_index)],
            input=Path(__file__).read_text(encoding="utf-8"),
            capture_output=True,
            text=True,
            timeout=240,
            check=False,
        )
        assert result.returncode == 0, (
            f"Container test failed:\n{result.stdout}\n{result.stderr}"
        )
