import json

import httpx
import pytest

from app.scripts.seed_tenants import SEED_DOCS, seed_documents


@pytest.fixture(autouse=True)
def tenant_keys(monkeypatch):
    monkeypatch.setenv("TENANT_A_API_KEY", "test-key-a")
    monkeypatch.setenv("TENANT_B_API_KEY", "test-key-b")


def test_seed_rerun_skips_documents_already_present():
    stored = {"tenant_a": [], "tenant_b": []}
    posts = []

    def handle(request):
        tenant = request.url.params["tenant_id"] if request.method == "GET" else json.loads(request.content)["tenant_id"]
        assert request.headers["X-API-Key"] == {"tenant_a": "test-key-a", "tenant_b": "test-key-b"}[tenant]
        if request.method == "GET":
            tenant_id = request.url.params["tenant_id"]
            return httpx.Response(200, json={"documents": stored[tenant_id]})

        doc = json.loads(request.content)
        posts.append(doc)
        stored[doc["tenant_id"]].append(doc["text"])
        return httpx.Response(200, json=doc)

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        seed_documents(client)
        seed_documents(client)

    assert posts == SEED_DOCS


def test_timeout_warns_and_later_rerun_skips_completed_write():
    stored = {"tenant_a": [], "tenant_b": []}
    posts = []

    def handle(request):
        if request.method == "GET":
            tenant_id = request.url.params["tenant_id"]
            return httpx.Response(200, json={"documents": stored[tenant_id]})

        doc = json.loads(request.content)
        posts.append(doc)
        stored[doc["tenant_id"]].append(doc["text"])
        if len(posts) == 1:
            raise httpx.ReadTimeout("response timed out", request=request)
        return httpx.Response(200, json=doc)

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        with pytest.raises(RuntimeError, match="may still complete"):
            seed_documents(client)
        seed_documents(client)

    assert posts == SEED_DOCS


def test_failed_read_does_not_add_document():
    requests = []

    def handle(request):
        requests.append(request.method)
        return httpx.Response(503)

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        with pytest.raises(httpx.HTTPStatusError):
            seed_documents(client)

    assert requests == ["GET"]
