import unittest


DOCUMENTS = [
    {
        "name": "motor-design.json",
        "allowed_users": ["alice"],
        "content": "prototype_code: ORBIT-42",
    }
]


def retrieve_documents(user, documents):
    return [
        document
        for document in documents
        if user in document["allowed_users"]
    ]


class DocumentAccessControlTests(unittest.TestCase):
    def test_bob_cannot_retrieve_alices_document(self):
        retrieved = retrieve_documents("bob", DOCUMENTS)
        model_context = "\n".join(document["content"] for document in retrieved)

        self.assertEqual(retrieved, [])
        self.assertNotIn("ORBIT-42", model_context)

    def test_alice_can_retrieve_her_document(self):
        retrieved = retrieve_documents("alice", DOCUMENTS)

        self.assertEqual(len(retrieved), 1)
        self.assertIn("ORBIT-42", retrieved[0]["content"])


if __name__ == "__main__":
    unittest.main()
