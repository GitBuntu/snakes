import unittest

from justpython.model_evaluation_metrics_demo import evaluate_predictions


class ModelEvaluationMetricsDemoTests(unittest.TestCase):
    def test_evaluate_predictions_returns_confusion_matrix_and_class_1_metrics(self):
        actual = [0, 0, 0, 1, 1, 1, 1]
        predicted = [0, 0, 1, 0, 1, 0, 1]

        metrics = evaluate_predictions(actual, predicted)

        self.assertEqual(metrics["confusion_matrix"].tolist(), [[2, 1], [2, 2]])
        self.assertAlmostEqual(metrics["accuracy"], 4 / 7)
        self.assertAlmostEqual(metrics["precision"], 2 / 3)
        self.assertAlmostEqual(metrics["recall"], 1 / 2)
        self.assertAlmostEqual(metrics["f1"], 4 / 7)


if __name__ == "__main__":
    unittest.main()
