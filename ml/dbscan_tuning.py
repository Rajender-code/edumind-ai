
import numpy as np
import pandas as pd

from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

np.random.seed(42)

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

X_scaled = StandardScaler().fit_transform(df[features])

results = []

for eps in [0.7, 0.9, 1.1, 1.3, 1.5, 1.8, 2.0]:

    for min_samples in [5, 8, 10, 15]:

        model = DBSCAN(
            eps=eps,
            min_samples=min_samples
        )

        labels = model.fit_predict(X_scaled)

        n_clusters = len(set(labels)) - (
            1 if -1 in labels else 0
        )

        noise_count = np.sum(labels == -1)

        non_noise_mask = labels != -1
        non_noise_labels = labels[non_noise_mask]

        silhouette = np.nan

        if (
            n_clusters >= 2
            and len(set(non_noise_labels)) >= 2
            and len(set(non_noise_labels)) < len(non_noise_labels)
        ):

            silhouette = silhouette_score(
                X_scaled[non_noise_mask],
                non_noise_labels
            )

        results.append({
            "eps": eps,
            "min_samples": min_samples,
            "clusters": n_clusters,
            "noise": noise_count,
            "silhouette": silhouette
        })

results_df = pd.DataFrame(results)

print("\n========== DBSCAN PARAMETER TUNING ==========")

print(
    results_df.round(3).to_string(index=False)
)

print("\n========== BEST VALID SILHOUETTE RESULT ==========")

valid_results = results_df.dropna(
    subset=["silhouette"]
)

if not valid_results.empty:

    best = valid_results.loc[
        valid_results["silhouette"].idxmax()
    ]

    print(best)

else:

    print("No valid clustering configuration found.")
