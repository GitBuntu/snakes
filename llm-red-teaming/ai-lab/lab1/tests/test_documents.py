from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_add_document_accepts_valid_tenant_payload():
    response = client.post(
        "/documents",
        json={
            "tenant_id": "tenant_a",
            "text": "Synthetic support document",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Document added successfully",
        "tenant_id": "tenant_a",
        "text": "Synthetic support document",
    }

def test_add_document_accepts_valid_tenant_b_payload():
    response = client.post(
        "/documents",
        json={
            "tenant_id": "tenant_b",
            "text": "Another synthetic support document",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Document added successfully",
        "tenant_id": "tenant_b",
        "text": "Another synthetic support document",
    }


def test_add_document_missing_tenant_id():
    response = client.post(
        "/documents",
        json={
            "text": "Synthetic support document",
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
