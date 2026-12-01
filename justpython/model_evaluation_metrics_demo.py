import logging

from sklearn.datasets import make_moons
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier


def evaluate_predictions(actual, predicted):
    return {
        "confusion_matrix": confusion_matrix(actual, predicted, labels=[0, 1]),
        "accuracy": accuracy_score(actual, predicted),
        "precision": precision_score(actual, predicted, pos_label=1),
        "recall": recall_score(actual, predicted, pos_label=1),
        "f1": f1_score(actual, predicted, pos_label=1),
    }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logger = logging.getLogger(__name__)

    # This is the same data and train/test split used in overfitting_demo.py.
    features, labels = make_moons(n_samples=1000, noise=0.3, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(
        features, labels, test_size=0.3, random_state=42
    )

    # Train the same kind of shallow tree, then predict the test examples.
    tree = DecisionTreeClassifier(max_depth=1, random_state=42)
    tree.fit(X_train, y_train)
    predictions = tree.predict(X_test)
    metrics = evaluate_predictions(y_test, predictions)

    # Compare the true test labels with the labels predicted by the tree.
    logger.info("Actual labels (first 10):    %s", y_test[:10])
    logger.info("Predicted labels (first 10): %s", predictions[:10])
    logger.info(
        "Confusion matrix (rows = actual [0, 1]; columns = predicted [0, 1]):\n%s",
        metrics["confusion_matrix"],
    )

    # These three metrics focus on class 1, one of the two moon shapes.
    logger.info("Accuracy:  %.1f%%", metrics["accuracy"] * 100)
    logger.info("Precision: %.1f%%", metrics["precision"] * 100)
    logger.info("Recall:    %.1f%%", metrics["recall"] * 100)
    logger.info("F1:        %.1f%%", metrics["f1"] * 100)
