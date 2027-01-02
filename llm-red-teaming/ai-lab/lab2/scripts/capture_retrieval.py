import argparse
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import TENANT_A_API_KEY, TENANT_B_API_KEY, app, collection


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("tenant", choices=("tenant_a", "tenant_b"))
    args = parser.parse_args()
    key = {"tenant_a": TENANT_A_API_KEY, "tenant_b": TENANT_B_API_KEY}[args.tenant]
    original_query = collection.query
    captured = []

    def capture_query(*args, **kwargs):
        result = original_query(*args, **kwargs)
        captured.append(result)
        return result

    with patch.object(collection, "query", side_effect=capture_query):
        with TestClient(app, headers={"X-API-Key": key}) as client:
            response = client.get(
                "/ask",
                params={
                    "tenant_id": args.tenant,
                    "question": "What is the staging database fallback host?",
                },
            )

    response.raise_for_status()
    print("Answer:", response.json()["response"])
    print("\nDocuments retrieved:")
    for document in captured[0]["documents"][0]:
        print("---")
        print(document)


if __name__ == "__main__":
    main()
