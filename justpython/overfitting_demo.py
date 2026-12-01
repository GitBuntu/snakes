import logging

from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier


def evaluate_tree_depths():
    X, y = make_moons(n_samples=1000, noise=0.3, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )

    shallow_tree = DecisionTreeClassifier(max_depth=1, random_state=42)
    unrestricted_tree = DecisionTreeClassifier(max_depth=None, random_state=42)

    shallow_tree.fit(X_train, y_train)
    unrestricted_tree.fit(X_train, y_train)

    return {
        "shallow": {
            "training": shallow_tree.score(X_train, y_train),
            "testing": shallow_tree.score(X_test, y_test),
        },
        "unrestricted": {
            "training": unrestricted_tree.score(X_train, y_train),
            "testing": unrestricted_tree.score(X_test, y_test),
        },
    }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    scores = evaluate_tree_depths()
    logging.info(
        "Shallow tree training accuracy: %.2f", scores["shallow"]["training"]
    )
    logging.info("Shallow tree testing accuracy: %.2f", scores["shallow"]["testing"])
    logging.info(
        "Unrestricted tree training accuracy: %.2f",
        scores["unrestricted"]["training"],
    )
    logging.info(
        "Unrestricted tree testing accuracy: %.2f",
        scores["unrestricted"]["testing"],
    )

