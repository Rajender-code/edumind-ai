
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.cluster import AgglomerativeClustering
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

from scipy.cluster.hierarchy import dendrogram, linkage

np.random.seed(42)

# Generate simulated student data
n = 600

df = pd.DataFrame({
    "quiz_score": np.random.randint(20, 101, n),
    "lesson_completion": np.random.randint(20, 101, n),
    "study_hours": np.random.uniform(1, 10, n),
    "attempts": np.random.randint(1, 8, n)
})

features = [
    "quiz_score",
    "lesson_completion",
    "study_hours",
    "attempts"
]

X = StandardScaler().fit_transform(df[features])

# Evaluate different cluster counts
print("\n========== HIERARCHICAL CLUSTER EVALUATION ==========")

for k in range(2, 7):

    model = AgglomerativeClustering(
        n_clusters=k,
        linkage="ward"
    )

    labels = model.fit_predict(X)

    score = silhouette_score(X, labels)

    print(
        f"Clusters: {k} | "
        f"Silhouette Score: {score:.3f}"
    )

# Final model with 3 clusters
model = AgglomerativeClustering(
    n_clusters=3,
    linkage="ward"
)

df["cluster"] = model.fit_predict(X)

print("\n========== CLUSTER DISTRIBUTION ==========")
print(df["cluster"].value_counts().sort_index())

print("\n========== CLUSTER PROFILES ==========")
print(
    df.groupby("cluster")[features]
    .mean()
    .round(2)
)

# Build dendrogram using a sample for readability
sample_size = 100

Z = linkage(
    X[:sample_size],
    method="ward"
)

plt.figure(figsize=(12, 6))

dendrogram(
    Z,
    truncate_mode="lastp",
    p=25
)

plt.title("Hierarchical Clustering Dendrogram")
plt.xlabel("Student Groups")
plt.ylabel("Distance")

plt.tight_layout()
plt.savefig("hierarchical_dendrogram.png")
plt.show()

print("\nDendrogram saved successfully.")
