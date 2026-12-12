
import numpy as np
import pandas as pd

import matplotlib.pyplot as plt

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

np.random.seed(42)

# Generate student dataset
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

# Scale features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Calculate inertia for different cluster counts
inertias = []

for k in range(1, 11):

    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    model.fit(X_scaled)

    inertias.append(model.inertia_)

    print(
        f"Clusters: {k} | "
        f"Inertia: {model.inertia_:.2f}"
    )

# Plot Elbow Curve
plt.figure(figsize=(9, 5))

plt.plot(
    range(1, 11),
    inertias,
    marker="o"
)

plt.xlabel("Number of Clusters")
plt.ylabel("Inertia (WCSS)")
plt.title("K-Means Elbow Method")

plt.xticks(range(1, 11))
plt.grid(True)

plt.tight_layout()
plt.savefig("elbow_method.png")

plt.show()

print("\nElbow plot saved as elbow_method.png")
