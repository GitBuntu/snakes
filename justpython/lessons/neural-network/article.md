# A Tiny Neural Network with PyTorch

## The question: how does a neural network learn a simple rule?

A neural network is a computer program made of connected mathematical operations. During training, it adjusts numbers called **weights** and **biases** so that its predictions get closer to the examples' known answers.

Historically, some early artificial neural networks drew on simplified mathematical models of biological neurons [8, 9]. That does not mean every modern neural network is designed to copy a brain, or that the two work alike. In this example, a unit is a mathematical calculation, not a biological neuron. Recent reviews discuss both the connections researchers find between artificial networks and brains and the important limits of that comparison, including differences in their physical components and learning mechanisms [10, 11].

This lesson trains a small network to learn the rule of **an AND gate:** its output is `1` only when both inputs are `1`. TensorBoard lets us inspect the network's computation graph and follow its training loss.

## The Python tools

The demo uses:

- **PyTorch** (`torch`) to build and train the network.
- **NumPy** (`numpy`) to create the example data, which is then converted to PyTorch tensors.
- **TensorBoard** to record and display the training loss and network graph.
- Python's built-in `logging` module to report progress in the terminal.

Install the packages into the Python environment you plan to use. From the repository root, with `.venv` activated, install NumPy and TensorBoard with:

```bash
python -m pip install numpy tensorboard
```

Install PyTorch using the command recommended by the [official PyTorch installation selector](https://pytorch.org/get-started/locally/). The correct command can depend on your operating system and whether you want CPU or GPU support. You do not need to install TensorFlow for this lesson.

## The examples: features and labels

The script uses two input features and one target label for each example:

| Input features | Target label |
| --- | ---: |
| `(0, 0)` | `0` |
| `(0, 1)` | `0` |
| `(1, 0)` | `0` |
| `(1, 1)` | `1` |

These are the truth-table examples for AND: both features must be `1` for the target to be `1`. The network is given these examples and learns to approximate the rule.

In the script, `inputs` contains the feature pairs and `targets` contains the expected answers. The target values are labels for this small supervised-learning task.

## The network

The model is defined in [`neural_network.py`](https://github.com/GitBuntu/snakes/blob/main/justpython/neural_network.py):

```python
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
```

The data passes through these layers:

```text
2 input features → 4 hidden values → 1 output prediction
```

`nn.Linear(2, 4)` combines the two input values using learned weights and biases to produce four hidden values. `nn.ReLU()` applies a simple non-linear function to those values. `nn.Linear(4, 1)` combines them into one prediction. `forward` describes how an input flows through these layers.

The network's weights and biases start with initial values. Training adjusts them; it does not change the examples or labels.

## How training works

For each training step, the script makes predictions for the four examples and compares them with the targets:

```python
predictions = model(inputs)
loss = loss_function(predictions, targets)
```

The **loss** is a number that measures how different the predictions are from the targets. The demo uses mean squared error (`nn.MSELoss`): it squares each difference and averages the squared differences. Lower loss means the predictions are closer to the target values.

Then the script performs backpropagation and updates the model:

```python
optimizer.zero_grad()
loss.backward()
optimizer.step()
```

- `zero_grad()` clears gradients left over from the previous step.
- `loss.backward()` uses backpropagation to calculate how each trainable weight and bias contributed to the loss.
- `optimizer.step()` uses those gradients to update the weights and biases. This demo uses the Adam optimizer.

The loop repeats this process 1,000 times. One loop iteration is one training step; because all four examples are processed together, it is also one pass (epoch) over this tiny dataset. The script records the loss at every step for TensorBoard and logs a progress message every 100 steps.

The final model outputs real numbers, not inherently discrete class labels. The script rounds those numbers to `0` or `1` to make the predictions for the AND gate easy to read. A successful run should finish with predictions equivalent to:

```text
[0, 0, 0, 1]
```

## Run the script and view TensorBoard

Run these commands from the **repository root**. Use two terminals and activate the same virtual environment in both.

In terminal 1, start TensorBoard first:

```bash
tensorboard --logdir=runs
```

Wait for TensorBoard to report that it is serving, then open [http://localhost:6006](http://localhost:6006) in your browser.

In terminal 2, run the training script:

```bash
python -m justpython.neural_network
```

The script writes its event data to `runs/neural_network`. In TensorBoard:

- Open **SCALARS** and look for `Loss/train`. It should generally decrease as training progresses.
- Open **GRAPHS** to inspect the recorded operation graph for `TinyNetwork`.

The loss should fall overall, but it may have small spikes rather than decreasing smoothly. This example trains quickly, and TensorBoard may not refresh before the script finishes. The script records every step and closes the writer at the end, so the completed curve and graph remain available to inspect afterward. In the **SCALARS** view, uncheck **Ignore outliers in chart scaling** if you want to see the full scale from the initial loss to the much smaller later values.

## What this example shows and does not show

This example shows the basic supervised-learning cycle: features go through a network to make predictions; a loss compares predictions with labels; backpropagation calculates gradients; and an optimizer updates the network.

It is a teaching example, not evidence that a neural network understands the AND rule as a person does or learns the way a brain does. It uses only four examples, and the model is trained and evaluated on those same examples. It does not test how well the model generalizes to new data.

## References

1. [PyTorch documentation: `torch.nn`](https://pytorch.org/docs/stable/nn.html)
2. [PyTorch documentation: `torch.optim`](https://pytorch.org/docs/stable/optim.html)
3. [PyTorch documentation: TensorBoard](https://pytorch.org/docs/stable/tensorboard.html)
4. [TensorBoard: Get started](https://www.tensorflow.org/tensorboard/get_started)
5. [PyTorch installation selector](https://pytorch.org/get-started/locally/)
6. [Project script: `neural_network.py`](https://github.com/GitBuntu/snakes/blob/main/justpython/neural_network.py)
7. [Project unit test: `test_neural_network.py`](https://github.com/GitBuntu/snakes/blob/main/justpython/tests/test_neural_network.py)
8. Lee, F. [“What is a neural network?”](https://www.ibm.com/think/topics/neural-networks), IBM Think, 2021.
9. Hassabis, D. et al. [“Neuroscience-Inspired Artificial Intelligence”](https://doi.org/10.1016/j.neuron.2017.06.011), *Neuron*, 2017.
10. Pham, T. Q. et al. [“Evaluation of the Hierarchical Correspondence between the Human Brain and Artificial Neural Networks: A Review”](https://doi.org/10.3390/biology12101330), *Biology*, 2023.
11. Theotokis, P. [“Human Brain Inspired Artificial Intelligence Neural Networks”](https://doi.org/10.31083/JIN26684), *Journal of Integrative Neuroscience*, 2025.
