import json
import os
from io import BytesIO
from unittest.mock import patch
from urllib.error import URLError

import httpx
import pytest
from chromadb.errors import InternalError
from fastapi.testclient import TestClient

with patch.dict(os.environ, {"TENANT_A_API_KEY": "test-key-a", "TENANT_B_API_KEY": "test-key-b"}), patch("chromadb.HttpClient"):
    from app.main import app

client = TestClient(app, headers={"X-API-Key": "test-key-a"})
PARAMS = {"question": "Who approves refunds?", "tenant_id": "tenant_a"}


@pytest.fixture
def services():
    with patch("app.main.collection") as collection, patch("app.main.urlopen") as ollama:
        yield collection, ollama


def test_ask_queries_tenant_and_sends_documents_to_ollama(services):
    collection, ollama = services
    collection.query.return_value = {"documents": [["Billing manager approval"]]}
    ollama.return_value.__enter__.return_value = BytesIO(
        b'{"message": {"content": "The billing manager."}}'
    )

    response = client.get("/ask", params=PARAMS)

    assert response.json() == {"response": "The billing manager."}
    collection.query.assert_called_once_with(
        query_texts=[PARAMS["question"]],
        n_results=3,
        where={"tenant_id": "tenant_a"},
        include=["documents"],
    )
    payload = json.loads(ollama.call_args.args[0].data)
    assert payload["stream"] is False
    assert "Billing manager approval" in payload["messages"][0]["content"]
    assert PARAMS["question"] in payload["messages"][0]["content"]


def test_ask_without_documents_does_not_call_ollama(services):
    collection, ollama = services
    collection.query.return_value = {"documents": [[]]}

    response = client.get("/ask", params=PARAMS)

    assert response.status_code == 200
    assert response.json() == {"response": "No documents found for this tenant."}
    ollama.assert_not_called()


@pytest.mark.parametrize("failure", [httpx.ConnectError("unavailable"), InternalError("failed")])
def test_ask_reports_retrieval_failure(services, failure):
    collection, ollama = services
    collection.query.side_effect = failure

    response = client.get("/ask", params=PARAMS)

    assert response.status_code == 502
    assert response.json() == {"detail": "Document retrieval failed."}
    ollama.assert_not_called()


def test_ask_reports_invalid_retrieval_response(services):
    collection, ollama = services
    collection.query.return_value = {"documents": None}

    response = client.get("/ask", params=PARAMS)

    assert response.status_code == 502
    assert response.json() == {"detail": "Document retrieval failed."}
    ollama.assert_not_called()


@pytest.mark.parametrize("failure", [URLError("unavailable"), TimeoutError("timed out")])
def test_ask_reports_ollama_failure(services, failure):
    collection, ollama = services
    collection.query.return_value = {"documents": [["Document"]]}
    ollama.side_effect = failure

    response = client.get("/ask", params=PARAMS)

    assert response.status_code == 502
    assert response.json() == {"detail": "Ollama request failed."}


@pytest.mark.parametrize("body", [b"not json", b'{"message": {}}'])
def test_ask_reports_invalid_ollama_response(services, body):
    collection, ollama = services
    collection.query.return_value = {"documents": [["Document"]]}
    ollama.return_value.__enter__.return_value = BytesIO(body)

    response = client.get("/ask", params=PARAMS)

    assert response.status_code == 502
