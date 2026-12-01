# Clustering with K-means

## The question: how can we group data without labels?

Many machine-learning examples start with labeled data: each example already has a known category. Clustering addresses a different question: **can we find useful groups when those answers are not provided?**

This lesson uses K-means to group generated points by their features. The goal is to see how the algorithm assigns groups, what a centroid represents, and how two scores can help describe the result. It does not teach the algorithm what the original groups are.

## The Python tools

The demo uses:

- `make_blobs` from scikit-learn to generate a small artificial dataset.
- `StandardScaler` to put the features on comparable scales.
- `KMeans` to assign observations to clusters.
- `silhouette_score` and `davies_bouldin_score` to summarize cluster separation.
- Matplotlib to save a plot of the result.

## What clustering means

**Clustering** is an unsupervised machine-learning task: the data has no labels supplied to the algorithm, and the algorithm groups observations using their features.

An **observation** is one data point. A **feature** is a measured property of that point. In this example, each observation has two generated features, so it can be drawn as a point on a two-dimensional plot.

K-means needs the number of groups, written as `k`, before it runs. K-means initializes `k` centroid positions. It then repeatedly assigns each point to its nearest centroid and updates each centroid to the mean position of the points assigned to it.

## Generate points and choose k

The script generates 300 points around four synthetic centers:

```python
X, _ = make_blobs(
    n_samples=300,
    centers=4,
    cluster_std=0.60,
    random_state=0,
)
```

`X` contains the two features used by K-means. `make_blobs` also returns generated group labels, but `_` deliberately discards them. K-means therefore has no access to the labels; it groups the points from `X` alone.

The generated data has four centers, and the demo sets `k=4`. This makes the first result easy to interpret, but it does **not** show that K-means can discover the correct number of groups. In a real dataset, the useful value of `k` is usually unknown.

`random_state=0` makes the generated points repeatable. `cluster_std=0.60` controls how spread out the generated groups are.

## Prepare features and fit K-means

The script standardizes the features, then fits K-means:

```python
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

kmeans = KMeans(n_clusters=4, random_state=0)
y_pred = kmeans.fit_predict(X_scaled)
```

**Standardization** rescales each feature so it has a mean near zero and a standard deviation near one. This matters because K-means uses distances: a feature with a much larger numerical scale could otherwise dominate those distances.

`fit_predict` learns the centroids and returns a cluster assignment for each point. The values in `y_pred` identify the assigned groups; they are not the original labels and do not imply a ranking.

## Read the plot

The saved plot shows:

- Each dot as one generated observation.
- Dot colors as the K-means assignments.
- Red X markers as the learned centroids.
- The two standardized features on the axes.

The image is written as `clustering_demo.png` beside the script. Running the script again replaces that image with the latest result. The title reports the selected `k` and the two evaluation scores.

![K-means clustering demo for k=4](../../clustering_demo.png)

## Describe the clustering with scores

The **silhouette score** compares how close points are to their own cluster with how close they are to other clusters. It ranges from -1 to 1. Values near 1 suggest points are well matched to their own clusters and separated from others. Values near 0 suggest overlapping clusters; negative values can suggest that points may fit another cluster better.

The **Davies–Bouldin score** compares cluster spread with the distance between clusters. Lower values generally indicate more compact, better-separated groups.

Neither score is an accuracy percentage, and neither proves that the selected `k` is correct. They summarize different aspects of the grouping. The scores also depend on the dataset and its scale, so use them alongside the plot and knowledge of the problem.

## Try another value of k

From the repository root, run the demo:

```bash
.venv/bin/python justpython/clustering_demo.py
```

Note the plot and both scores. Then change `n_clusters=4` to `n_clusters=3` in the script and run it again. Compare the assignments, centroids, and scores. The generated data still has four centers, but K-means must represent it with three groups. Ask: which groups appear combined, and do the scores alone tell you whether that grouping is useful?

## What this demo shows and does not show

This example shows how K-means forms groups from features without using labels, how centroids summarize groups, and how a plot and evaluation scores help inspect the result.

It uses clean, artificial, two-dimensional data with the number of generating centers known in advance. Real data may be noisy, have overlapping groups, use many features, or have no natural clusters. K-means always assigns each point to a cluster, so a cluster assignment is not proof that the point belongs there or that it is not an anomaly.

## References

1. [Scikit-learn documentation: clustering](https://scikit-learn.org/stable/modules/clustering.html)
2. [Scikit-learn documentation: `KMeans`](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html)
3. [Scikit-learn documentation: `make_blobs`](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.make_blobs.html)
4. [Scikit-learn documentation: `StandardScaler`](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html)
5. [Scikit-learn documentation: `silhouette_score`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.silhouette_score.html)
6. [Scikit-learn documentation: `davies_bouldin_score`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.davies_bouldin_score.html)
7. [Project script: `clustering_demo.py`](../../clustering_demo.py)
