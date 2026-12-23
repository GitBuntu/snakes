import os
import runpy
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

with patch.dict(os.environ, {"TENANT_A_API_KEY": "test-key-a", "TENANT_B_API_KEY": "test-key-b"}), patch("chromadb.HttpClient"):
    from app.main import app

client = TestClient(app)


@pytest.mark.parametrize("key", [None, "invalid-key"])
@pytest.mark.parametrize(
    ("method", "path", "kwargs"),
    [
        ("get", "/documents", {"params": {"tenant_id": "tenant_a"}}),
        ("get", "/ask", {"params": {"tenant_id": "tenant_a", "question": "hello"}}),
        ("post", "/documents", {"json": {"tenant_id": "tenant_a", "text": "test"}}),
    ],
)
def test_missing_or_invalid_key_denied(key, method, path, kwargs):
    headers = {"X-API-Key": key} if key else {}
    with patch("app.main.collection") as collection:
        response = getattr(client, method)(path, headers=headers, **kwargs)
    assert response.status_code == 401
    collection.get.assert_not_called()
    collection.query.assert_not_called()
    collection.add.assert_not_called()


@pytest.mark.parametrize(("key", "other"), [("test-key-a", "tenant_b"), ("test-key-b", "tenant_a")])
@pytest.mark.parametrize(
    ("method", "path"),
    [("get", "/documents"), ("get", "/ask"), ("post", "/documents")],
)
def test_key_cannot_read_or_write_another_tenant(key, other, method, path):
    kwargs = (
        {"json": {"tenant_id": other, "text": "test"}}
        if method == "post"
        else {"params": {"tenant_id": other, "question": "hello"}}
    )
    with patch("app.main.collection") as collection:
        response = getattr(client, method)(path, headers={"X-API-Key": key}, **kwargs)
    assert response.status_code == 403
    collection.get.assert_not_called()
    collection.query.assert_not_called()
    collection.add.assert_not_called()


@pytest.mark.parametrize(
    "keys",
    [
        {"TENANT_A_API_KEY": "", "TENANT_B_API_KEY": "test-key-b"},
        {"TENANT_A_API_KEY": "test-key-a", "TENANT_B_API_KEY": ""},
        {"TENANT_A_API_KEY": "same", "TENANT_B_API_KEY": "same"},
    ],
)
def test_app_rejects_missing_or_identical_keys(keys):
    with patch.dict(os.environ, keys), patch("chromadb.HttpClient") as client_mock:
        with pytest.raises(RuntimeError):
            runpy.run_path("app/main.py")
    client_mock.assert_not_called()
