from pathlib import Path
import logging

import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import make_blobs
from sklearn.ensemble import IsolationForest
from sklearn.metrics import confusion_matrix, precision_score, recall_score
from sklearn.preprocessing import StandardScaler

logging.basicConfig(level=logging.INFO)


def isolation_forest_demo():
    # Generate 300 normal observations and 20 observations far outside the cluster.
    X, _ = make_blobs(n_samples=300, centers=1, cluster_std=0.60, random_state=42)
    outliers = np.array(
        [
            [-8.0, -8.0],
            [-8.0, -6.0],
            [-7.0, -9.0],
            [-6.0, -8.0],
            [-9.0, -5.0],
            [8.0, 8.0],
            [8.0, 6.0],
            [7.0, 9.0],
            [6.0, 8.0],
            [9.0, 5.0],
            [-8.0, 8.0],
            [-7.0, 7.0],
            [-9.0, 6.0],
            [-6.0, 9.0],
            [-8.0, 5.0],
            [8.0, -8.0],
            [7.0, -7.0],
            [9.0, -6.0],
            [6.0, -9.0],
            [8.0, -5.0],
        ]
    )
    X = np.concatenate([X, outliers], axis=0)

    y_true = np.zeros(X.shape[0], dtype=int)
    y_true[-20:] = 1

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    results = {}
    for contamination in (0.05, 0.10):
        model = IsolationForest(
            n_estimators=200,
            contamination=contamination,
            random_state=42,
        )
        model.fit(X_scaled)

        predictions = model.predict(X_scaled)
        y_pred_binary = np.where(predictions == -1, 1, 0)
        anomaly_scores = model.decision_function(X_scaled)

        cm = confusion_matrix(y_true, y_pred_binary, labels=[0, 1])
        precision = precision_score(y_true, y_pred_binary, pos_label=1)
        recall = recall_score(y_true, y_pred_binary, pos_label=1)

        results[contamination] = {
            "predictions": y_pred_binary,
            "anomaly_scores": anomaly_scores,
            "confusion_matrix": cm,
            "precision": precision,
            "recall": recall,
        }

        logging.info(
            "Contamination %.2f: detected=%d, precision=%.2f, recall=%.2f",
            contamination,
            int(y_pred_binary.sum()),
            precision,
            recall,
        )
        logging.info(
            "Confusion matrix (rows=actual [0,1], columns=predicted [0,1]):\n%s",
            cm,
        )

    primary_contamination = 0.10
    primary = results[primary_contamination]
    y_pred_binary = primary["predictions"]

    plt.figure(figsize=(8, 6))
    normal_mask = y_pred_binary == 0
    anomaly_mask = y_pred_binary == 1

    plt.scatter(
        X_scaled[normal_mask, 0],
        X_scaled[normal_mask, 1],
        c="tab:blue",
        s=50,
        alpha=0.75,
        label="Normal",
    )
    plt.scatter(
        X_scaled[anomaly_mask, 0],
        X_scaled[anomaly_mask, 1],
        c="tab:red",
        s=70,
        marker="x",
        linewidths=2,
        label="Anomaly",
    )
    plt.title(
        "Isolation Forest "
        f"(contamination={primary_contamination:.2f})\n"
        f"Detected anomalies: {int(y_pred_binary.sum())}, "
        f"Precision: {primary['precision']:.2f}, "
        f"Recall: {primary['recall']:.2f}"
    )
    plt.xlabel("Feature 1")
    plt.ylabel("Feature 2")
    plt.legend()
    plt.grid()
    plt.savefig(
        Path(__file__).with_name("isolation_forest_demo.png"),
        dpi=150,
        bbox_inches="tight",
    )


if __name__ == "__main__":
    isolation_forest_demo()

