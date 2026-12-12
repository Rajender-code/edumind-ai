
import numpy as np
import pandas as pd

from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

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

X = df[features]

# Scale data
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Train DBSCAN
model = DBSCAN(
    eps=0.7,
    min_samples=8
)

labels = model.fit_predict(X_scaled)

df["cluster"] = labels

# Cluster distribution
print("\n========== DBSCAN CLUSTER DISTRIBUTION ==========")

print(
    df["cluster"]
    .value_counts()
    .sort_index()
)

# Count clusters and noise
n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
n_noise = list(labels).count(-1)

print("\nNumber of clusters:", n_clusters)
print("Number of noise points:", n_noise)

# Silhouette score, only when valid
unique_labels = set(labels)
valid_cluster_count = len(unique_labels - {-1})

if valid_cluster_count >= 2 and valid_cluster_count < len(labels):

    score = silhouette_score(
        X_scaled,
        labels
    )

    print("Silhouette Score:", round(score, 3))

else:

    print("Silhouette Score: Not defined for this clustering result")

# Cluster profiles excluding noise
print("\n========== CLUSTER PROFILES ==========")

clustered_data = df[df["cluster"] != -1]

if not clustered_data.empty:

    print(
        clustered_data.groupby("cluster")[features]
        .mean()
        .round(2)
    )

else:

    print("No clusters were discovered.")
