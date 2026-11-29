import unittest

from justpython.loss_demo import (
    loss_at_weight,
    mean_squared_error,
    squared_error,
)


class LossDemoTests(unittest.TestCase):
    def test_squared_error_measures_distance_from_actual_value(self):
        self.assertEqual(squared_error(2.0, 5.0), 9.0)
        self.assertEqual(squared_error(5.0, 2.0), 9.0)

    def test_squared_error_is_zero_for_matching_values(self):
        self.assertEqual(squared_error(3.0, 3.0), 0.0)

    def test_mean_squared_error_averages_individual_errors(self):
        actual = [2.0, 4.0, 6.0]
        predicted = [1.0, 5.0, 6.0]

        self.assertAlmostEqual(mean_squared_error(actual, predicted), 2.0 / 3.0)

    def test_mean_squared_error_rejects_different_list_lengths(self):
        with self.assertRaises(ValueError):
            mean_squared_error([1.0, 2.0], [1.0])

    def test_mean_squared_error_rejects_empty_lists(self):
        with self.assertRaises(ValueError):
            mean_squared_error([], [])

    def test_loss_at_weight_uses_linear_predictions(self):
        input_values = [1.0, 2.0, 3.0]
        actual_values = [2.0, 4.0, 6.0]

        self.assertEqual(loss_at_weight(2.0, input_values, actual_values), 0.0)
        self.assertEqual(loss_at_weight(1.0, input_values, actual_values), 14.0 / 3.0)


if __name__ == "__main__":
    unittest.main()
