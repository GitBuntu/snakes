import unittest

import numpy as np

from justpython.logistic_regression_demo import (
    binary_cross_entropy,
    predict,
    predict_probabilities,
    sigmoid,
    train_logistic_regression,
)


class LogisticRegressionDemoTests(unittest.TestCase):
    def test_sigmoid_maps_zero_to_half(self):
        self.assertAlmostEqual(sigmoid(0.0), 0.5)

    def test_training_reduces_binary_cross_entropy(self):
        features = np.array([[0.0], [1.0], [2.0], [3.0]])
        labels = np.array([0, 0, 1, 1])

        weights, bias = train_logistic_regression(features, labels)
        probabilities = predict_probabilities(features, weights, bias)

        self.assertLess(
            binary_cross_entropy(labels, probabilities),
            binary_cross_entropy(labels, np.full(len(labels), 0.5)),
        )
        np.testing.assert_array_equal(predict(features, weights, bias), labels)

    def test_training_rejects_non_binary_labels(self):
        with self.assertRaises(ValueError):
            train_logistic_regression([[0.0], [1.0]], [0, 2])


if __name__ == "__main__":
    unittest.main()
