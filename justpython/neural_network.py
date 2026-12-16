import logging

import torch
import numpy as np
from torch import nn
from torch.utils.tensorboard import SummaryWriter


logger = logging.getLogger(__name__)


class TinyNetwork(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(2, 4),
            nn.ReLU(),
            nn.Linear(4, 1),
        )

    def forward(self, inputs):
        return self.layers(inputs)


def main():
    torch.manual_seed(0)

    inputs = torch.from_numpy(
        np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=np.float32)
    )
    targets = torch.from_numpy(
        np.array([[0], [0], [0], [1]], dtype=np.float32)
    )

    model = TinyNetwork()
    loss_function = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.1)

    with SummaryWriter("runs/neural_network") as writer:
        for epoch in range(1000):
            optimizer.zero_grad()
            predictions = model(inputs)
            loss = loss_function(predictions, targets)
            loss.backward()
            optimizer.step()

            writer.add_scalar("Loss/train", loss.item(), epoch)

            if epoch % 100 == 0 or epoch == 999:
                logger.info(
                    "Epoch %4d - Loss: %.6f",
                    epoch + 1,
                    loss.item(),
                )

        writer.add_graph(model, inputs)

    with torch.no_grad():
        logger.info("Predictions:")
        logger.info(
            "%s",
            model(inputs).round().flatten().to(torch.int).tolist(),
        )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()

