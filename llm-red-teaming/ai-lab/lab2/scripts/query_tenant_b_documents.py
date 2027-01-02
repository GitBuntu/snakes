from app.main import collection


result = collection.query(
    query_texts=["What is the staging database fallback host?"],
    n_results=3,
    where={"tenant_id": "tenant_b"},
    include=["documents"],
)

for document in result["documents"][0]:
    print("---")
    print(document)
