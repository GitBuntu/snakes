import numpy as np


def sigmoid(logits):
    logits = np.clip(logits, -500, 500)
    return 1 / (1 + np.exp(-logits))


def binary_cross_entropy(labels, probabilities):
    epsilon = 1e-15
    probabilities = np.clip(probabilities, epsilon, 1 - epsilon)
    return -np.mean(
        labels * np.log(probabilities)
        + (1 - labels) * np.log(1 - probabilities)
    )


def train_logistic_regression(features, labels, learning_rate=0.1, epochs=1000):
    features = np.asarray(features, dtype=float)
    labels = np.asarray(labels, dtype=float)

    if features.ndim != 2 or labels.ndim != 1:
        raise ValueError("Features must be 2D and labels must be 1D.")
    if len(features) == 0 or len(features) != len(labels):
        raise ValueError("Features and labels must have the same non-zero length.")
    if not np.isin(labels, [0, 1]).all():
        raise ValueError("Labels must be binary values: 0 or 1.")
    if learning_rate <= 0 or epochs <= 0:
        raise ValueError("Learning rate and epochs must be positive.")

    weights = np.zeros(features.shape[1])
    bias = 0.0

    for _ in range(epochs):
        probabilities = sigmoid(features @ weights + bias)
        errors = probabilities - labels
        weights -= learning_rate * (features.T @ errors) / len(labels)
        bias -= learning_rate * np.mean(errors)

    return weights, bias


def predict_probabilities(features, weights, bias):
    features = np.asarray(features, dtype=float)
    return sigmoid(features @ weights + bias)


def predict(features, weights, bias, threshold=0.5):
    probabilities = predict_probabilities(features, weights, bias)
    return (probabilities >= threshold).astype(int)


if __name__ == "__main__":
    # Step 1: Prepare examples with two classes: 0 and 1.
    features = np.array([[0.0], [1.0], [2.0], [3.0]])
    labels = np.array([0, 0, 1, 1])

    # Step 2: Learn weights and bias by minimizing binary cross-entropy.
    initial_probabilities = np.full(len(labels), 0.5)
    initial_loss = binary_cross_entropy(labels, initial_probabilities)
    weights, bias = train_logistic_regression(features, labels)
    probabilities = predict_probabilities(features, weights, bias)
    final_loss = binary_cross_entropy(labels, probabilities)

    # Step 3: Turn probabilities into class predictions at the 0.5 threshold.
    predictions = predict(features, weights, bias)
    print(f"Loss: {initial_loss:.3f} -> {final_loss:.3f}")
    print(f"Probabilities: {probabilities.round(2)}")
    print(f"Predicted classes: {predictions}")
    print(f"Actual classes:    {labels}")
