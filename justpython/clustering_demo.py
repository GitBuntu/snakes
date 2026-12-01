from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, davies_bouldin_score
from sklearn.decomposition import PCA

def clustering_demo():
    # Create 300 2D points using make_blobs
    X, _ = make_blobs(n_samples=300, centers=4, cluster_std=0.60, random_state=0)

    # Standardize the points, fit KMeans(n_clusters=4), and calculate silhouette score and Davies-Bouldin score
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    kmeans = KMeans(n_clusters=4, random_state=0)
    y_pred = kmeans.fit_predict(X_scaled)

    silhouette_avg = silhouette_score(X_scaled, y_pred)
    davies_bouldin_avg = davies_bouldin_score(X_scaled, y_pred)

    # Plot the points with different colors for the predicted clusters
    plt.figure(figsize=(8, 6))
    plt.scatter(X_scaled[:, 0], X_scaled[:, 1], c=y_pred, s=50, cmap='viridis')
    centers = kmeans.cluster_centers_
    plt.scatter(centers[:, 0], centers[:, 1], c='red', s=200, alpha=0.75, marker='X', label='Centroids')
    plt.title(f'KMeans Clustering (k={kmeans.n_clusters})\nSilhouette Score: {silhouette_avg:.2f}, Davies-Bouldin Score: {davies_bouldin_avg:.2f}')
    plt.xlabel('Feature 1')
    plt.ylabel('Feature 2')
    plt.legend()
    plt.grid()
    plt.savefig(Path(__file__).with_name("clustering_demo.png"), dpi=150, bbox_inches="tight")

if __name__ == "__main__":
    clustering_demo()