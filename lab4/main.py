"""
Lab 4: K-Means clustering from scratch (no sklearn KMeans)
- Implements KMeans with k-means++ init, convergence by centroid shift
- Generates a 2D dataset and visualizes clustered result
"""

import math
import random
from typing import Optional

import numpy as np
import matplotlib.pyplot as plt


class KMeansScratch:
    """K-Means clustering implemented from scratch using NumPy.

    Parameters:
    - n_clusters: number of clusters (k)
    - max_iter: maximum iterations
    - tol: convergence tolerance on centroid shift (L2)
    - random_state: seed for reproducibility
    - init: 'kmeans++' or 'random'
    """

    def __init__(
        self,
        n_clusters: int = 2,
        max_iter: int = 300,
        tol: float = 1e-4,
        random_state: Optional[int] = 4,
        init: str = "kmeans++",
    ) -> None:
        if n_clusters < 1:
            raise ValueError("n_clusters must be >= 1")
        if init not in {"kmeans++", "random"}:
            raise ValueError("init must be 'kmeans++' or 'random'")
        self.n_clusters = n_clusters
        self.max_iter = max_iter
        self.tol = tol
        self.random_state = random_state
        self.init = init
        self.cluster_centers_: Optional[np.ndarray] = None
        self.inertia_: Optional[float] = None  # Sum of squared distances to nearest center

    def _set_seed(self) -> None:
        if self.random_state is not None:
            np.random.seed(self.random_state)
            random.seed(self.random_state)

    def _euclidean_distances(self, X: np.ndarray, centers: np.ndarray) -> np.ndarray:
        # Returns shape (n_samples, n_clusters)
        return np.linalg.norm(X[:, None, :] - centers[None, :, :], axis=2)

    def _init_centers_random(self, X: np.ndarray) -> np.ndarray:
        self._set_seed()
        idx = np.random.choice(X.shape[0], self.n_clusters, replace=False)
        return X[idx].copy()

    def _init_centers_kmeanspp(self, X: np.ndarray) -> np.ndarray:
        self._set_seed()
        n_samples, _ = X.shape
        centers = []
        # 1) pick first center uniformly at random
        first_idx = np.random.randint(0, n_samples)
        centers.append(X[first_idx])
        # 2) pick remaining centers with prob proportional to squared distance to closest center
        for _ in range(1, self.n_clusters):
            dists = np.min(self._euclidean_distances(X, np.vstack(centers)), axis=1)
            probs = dists**2
            total = probs.sum()
            if total == 0:
                # All points are identical, just pick random
                next_idx = np.random.randint(0, n_samples)
            else:
                probs = probs / total
                next_idx = np.random.choice(n_samples, p=probs)
            centers.append(X[next_idx])
        return np.vstack(centers)

    def _init_centers(self, X: np.ndarray) -> np.ndarray:
        if self.init == "random":
            return self._init_centers_random(X)
        return self._init_centers_kmeanspp(X)

    def fit(self, X: np.ndarray) -> "KMeansScratch":
        X = np.asarray(X, dtype=float)
        if X.ndim != 2:
            raise ValueError("X must be 2D array [n_samples, n_features]")
        if X.shape[0] < self.n_clusters:
            raise ValueError("n_samples must be >= n_clusters")

        centers = self._init_centers(X)

        for it in range(self.max_iter):
            # 1) assign labels
            dists = self._euclidean_distances(X, centers)
            labels = np.argmin(dists, axis=1)

            # 2) recompute centers
            new_centers = centers.copy()
            for k in range(self.n_clusters):
                members = X[labels == k]
                if members.size == 0:
                    # empty cluster: reinitialize to a random datapoint farthest from any center
                    farthest_idx = np.argmax(np.min(dists, axis=1))
                    new_centers[k] = X[farthest_idx]
                else:
                    new_centers[k] = members.mean(axis=0)

            # 3) check convergence
            shift = np.linalg.norm(new_centers - centers)
            centers = new_centers
            if shift <= self.tol:
                break

        # compute inertia
        dists = self._euclidean_distances(X, centers)
        min_sq = np.min(dists, axis=1) ** 2
        self.inertia_ = float(min_sq.sum())
        self.cluster_centers_ = centers
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.cluster_centers_ is None:
            raise RuntimeError("Model not fitted. Call fit(X) first.")
        X = np.asarray(X, dtype=float)
        dists = np.linalg.norm(X[:, None, :] - self.cluster_centers_[None, :, :], axis=2)
        return np.argmin(dists, axis=1)


def make_synthetic_data(n_samples: int = 1000, random_state: int = 4) -> np.ndarray:
    """Generate a simple 2D dataset with two Gaussian blobs (no sklearn)."""
    rng = np.random.default_rng(random_state)
    n1 = n_samples // 2
    n2 = n_samples - n1
    # Blob 1
    mean1 = np.array([0.0, 0.0])
    cov1 = np.array([[1.2, 0.3], [0.3, 1.0]])
    X1 = rng.multivariate_normal(mean1, cov1, size=n1)
    # Blob 2
    mean2 = np.array([4.0, 4.0])
    cov2 = np.array([[1.0, -0.2], [-0.2, 1.2]])
    X2 = rng.multivariate_normal(mean2, cov2, size=n2)
    X = np.vstack([X1, X2])
    return X


def main():
    print("== K-Means from scratch demo ==")
    # Dataset
    X = make_synthetic_data(n_samples=1000, random_state=4)

    # Model
    model = KMeansScratch(n_clusters=2, max_iter=200, tol=1e-4, random_state=4, init="kmeans++")
    model.fit(X)
    yhat = model.predict(X)

    # Report
    print(f"Inertia (sum of squared distances): {model.inertia_:.4f}")
    print(f"Centroids:\n{model.cluster_centers_}")

    # Plot clusters
    clusters = np.unique(yhat)
    colors = ["tab:blue", "tab:orange", "tab:green", "tab:red", "tab:purple", "tab:brown"]
    for i, cluster in enumerate(clusters):
        row_ix = np.where(yhat == cluster)
        plt.scatter(X[row_ix, 0], X[row_ix, 1], s=10, color=colors[i % len(colors)], label=f"cluster {cluster}")
    # Plot centroids
    plt.scatter(model.cluster_centers_[:, 0], model.cluster_centers_[:, 1], s=120, marker="X", color="black", label="centroids")
    plt.title("K-Means (scratch) clustering")
    plt.legend()
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
