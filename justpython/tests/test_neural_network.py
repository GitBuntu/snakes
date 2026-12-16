import unittest

import torch
from torch import nn

from justpython.neural_network import TinyNetwork


class TinyNetworkTests(unittest.TestCase):
    def test_forward_returns_one_prediction_per_example(self):
        model = TinyNetwork()
        inputs = torch.tensor([[0.0, 0.0], [1.0, 1.0]])

        predictions = model(inputs)

        self.assertEqual(tuple(predictions.shape), (2, 1))

    def test_training_learns_and_gate_examples(self):
        torch.manual_seed(0)
        inputs = torch.tensor(
            [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
        )
        targets = torch.tensor([[0.0], [0.0], [0.0], [1.0]])
        model = TinyNetwork()
        loss_function = nn.MSELoss()
        optimizer = torch.optim.Adam(model.parameters(), lr=0.1)

        for _ in range(1000):
            optimizer.zero_grad()
            loss = loss_function(model(inputs), targets)
            loss.backward()
            optimizer.step()

        with torch.no_grad():
            predictions = model(inputs).round().to(torch.int)

        self.assertEqual(predictions.flatten().tolist(), [0, 0, 0, 1])


if __name__ == "__main__":
    unittest.main()