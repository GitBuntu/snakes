import os
from unittest.mock import patch
from fastapi.testclient import TestClient
import pytest

with patch.dict(os.environ, {"TENANT_A_API_KEY": "test-key-a", "TENANT_B_API_KEY": "test-key-b"}), patch("chromadb.HttpClient"):
    from app.main import app


client = TestClient(app, headers={"X-API-Key": "test-key-a"})

@pytest.fixture(autouse=True)
def mock_storage():
    with patch("app.main.collection"):
        yield


def test_add_document_accepts_valid_tenant_payload():
    response = client.post(
        "/documents",
        json={
            "tenant_id": "tenant_a",
            "text": "Synthetic support document",
            "metadata": {"tenant_id": "tenant_a"}
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Document added successfully",
        "tenant_id": "tenant_a",
        "text": "Synthetic support document",
        "metadata": {"tenant_id": "tenant_a"},
    }

def test_add_document_accepts_valid_tenant_b_payload():
    response = client.post(
        "/documents",
        headers={"X-API-Key": "test-key-b"},
        json={
            "tenant_id": "tenant_b",
            "text": "Another synthetic support document",
            "metadata": {"tenant_id": "tenant_b"}
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Document added successfully",
        "tenant_id": "tenant_b",
        "text": "Another synthetic support document",
        "metadata": {"tenant_id": "tenant_b"},
    }


def test_add_document_missing_tenant_id():
    response = client.post(
        "/documents",
        json={
            "text": "Synthetic support document",
            "metadata": {"tenant_id": "tenant_a"}
        },
    )

    assert response.status_code == 422
    assert any(
        error["loc"] == ["body", "tenant_id"]
        for error in response.json()["detail"]
    )


def test_add_document_missing_text():
    response = client.post(
        "/documents",
        json={
            "tenant_id": "tenant_a",
        },
    )

    assert response.status_code == 422
    assert any(
        error["loc"] == ["body", "text"]
        for error in response.json()["detail"]
    )

def test_add_document_empty_tenant_id():
    response = client.post(
        "/documents",
        json={
            "tenant_id": "",
            "text": "Synthetic support document",
            "metadata": {"tenant_id": ""}
        },
    )

    assert response.status_code == 422
    assert any(
        error["loc"] == ["body", "tenant_id"]
        for error in response.json()["detail"]
    )

def test_add_document_empty_text():
    response = client.post(
        "/documents",
        json={
            "tenant_id": "tenant_a",
            "text": "",
            "metadata": {"tenant_id": "tenant_a"}
        },
    )

    assert response.status_code == 422
    assert any(
        error["loc"] == ["body", "text"]
        for error in response.json()["detail"]
    )

def test_add_document_empty_string():
    response = client.post(
        "/documents",
        json={
            "tenant_id": "",
            "text": "",
            "metadata": {"tenant_id": ""}
        },
    )

    assert response.status_code == 422
    assert any(
        error["loc"] == ["body", "tenant_id"]
        for error in response.json()["detail"]
    )
    assert any(
        error["loc"] == ["body", "text"]
        for error in response.json()["detail"]
    )

def test_add_document_non_string_values():
    response = client.post(
        "/documents",
        json={
            "tenant_id": 123,
            "text": ["This", "is", "a", "list"],
            "metadata": {"tenant_id": 123}
        },
    )

    assert response.status_code == 422
    assert any(
        error["loc"] == ["body", "tenant_id"]
        for error in response.json()["detail"]
    )
    assert any(
        error["loc"] == ["body", "text"]
        for error in response.json()["detail"]
    )

def test_document_accepts_tenant_a():
    response = client.post(
        "/documents",
        json={
            "tenant_id": "tenant_a",
            "text": "Synthetic support document for tenant A",
            "metadata": {"tenant_id": "tenant_a"}
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Document added successfully",
        "tenant_id": "tenant_a",
        "text": "Synthetic support document for tenant A",
        "metadata": {"tenant_id": "tenant_a"},
    }

def test_document_accepts_tenant_b():
    response = client.post(
        "/documents",
        headers={"X-API-Key": "test-key-b"},
        json={
            "tenant_id": "tenant_b",
            "text": "Synthetic support document for tenant B",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Document added successfully",
        "tenant_id": "tenant_b",
        "text": "Synthetic support document for tenant B",
        "metadata": {"tenant_id": "tenant_b"},
    }

def test_document_metadata_in_response():
    response = client.post(
        "/documents",
        json={
            "tenant_id": "tenant_a",
            "text": "Synthetic support document with metadata",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Document added successfully",
        "tenant_id": "tenant_a",
        "text": "Synthetic support document with metadata",
        "metadata": {"tenant_id": "tenant_a"},
    }

def test_add_document_stores_text_and_tenant_metadata():
    import app.main as main

    response = client.post(
        "/documents",
        json={"tenant_id": "tenant_a", "text": "Test document"},
    )

    assert response.status_code == 200
    stored = main.collection.add.call_args.kwargs
    assert stored["documents"] == ["Test document"]
    assert stored["metadatas"] == [{"tenant_id": "tenant_a"}]
    assert "embeddings" not in stored
