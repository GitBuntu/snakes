import unittest

import numpy as np

from justpython.vectors import cosine_similarity, rank_passages


class CosineSimilarityTests(unittest.TestCase):
    def test_identical_vectors_have_similarity_one(self):
        self.assertAlmostEqual(cosine_similarity([1, 2], [1, 2]), 1.0)

    def test_orthogonal_vectors_have_similarity_zero(self):
        self.assertAlmostEqual(cosine_similarity([1, 0], [0, 1]), 0.0)

    def test_rejects_vectors_with_different_dimensions(self):
        with self.assertRaises(ValueError):
            cosine_similarity([1, 2], [1])

    def test_rejects_zero_vectors(self):
        with self.assertRaises(ValueError):
            cosine_similarity([0, 0], [1, 2])

    def test_rank_passages_orders_by_cosine_similarity(self):
        query = np.array([1.0, 0.0])
        passage_vectors = np.array([[0.0, 1.0], [0.8, 0.6], [1.0, 0.0]])
        passages = ["unrelated", "similar", "best match"]

        results = rank_passages(query, passage_vectors, passages, top_k=2)

        self.assertEqual([passage for _, passage in results], ["best match", "similar"])
        self.assertAlmostEqual(results[0][0], 1.0)


if __name__ == "__main__":
    unittest.main()
