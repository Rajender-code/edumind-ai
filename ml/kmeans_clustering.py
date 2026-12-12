
import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

np.random.seed(42)

# Generate simulated student learning data
n = 600

df = pd.DataFrame({
    "quiz_score": np.random.randint(20, 101, n),
    "lesson_completion": np.random.randint(20, 101, n),
    "study_hours": np.random.uniform(1, 10, n),
    "attempts": np.random.randint(1, 8, n)
})

# Select clustering features
X = df[[
    "quiz_score",
    "lesson_completion",
    "study_hours",
    "attempts"
]]

# Scale features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Find a suitable number of clusters
print("\n========== K-MEANS CLUSTER EVALUATION ==========")

for k in range(2, 7):

    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    labels = model.fit_predict(X_scaled)

    score = silhouette_score(X_scaled, labels)

    print(
        f"Clusters: {k} | "
        f"Silhouette Score: {score:.3f}"
    )

# Train final model with 3 clusters
kmeans = KMeans(
    n_clusters=3,
    random_state=42,
    n_init=10
)

df["cluster"] = kmeans.fit_predict(X_scaled)

print("\n========== STUDENT CLUSTER DISTRIBUTION ==========")
print(df["cluster"].value_counts().sort_index())

print("\n========== CLUSTER PROFILES ==========")

print(
    df.groupby("cluster")[[
        "quiz_score",
        "lesson_completion",
        "study_hours",
        "attempts"
    ]].mean().round(2)
)
