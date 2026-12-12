
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

np.random.seed(42)

# Generate simulated student dataset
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

# Standardize features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# PCA: reduce 4 features to 2 components
pca = PCA(n_components=2)

X_pca = pca.fit_transform(X_scaled)

pca_df = pd.DataFrame(
    X_pca,
    columns=["PC1", "PC2"]
)

print("\n========== PCA RESULTS ==========")

print("\nOriginal feature count:", X.shape[1])
print("Reduced feature count:", X_pca.shape[1])

print("\nExplained variance ratio:")
print(pca.explained_variance_ratio_.round(4))

print(
    "\nTotal variance retained:",
    round(pca.explained_variance_ratio_.sum() * 100, 2),
    "%"
)

print("\nPCA sample:")
print(pca_df.head())

# Visualize reduced data
plt.figure(figsize=(9, 6))

plt.scatter(
    pca_df["PC1"],
    pca_df["PC2"],
    alpha=0.6
)

plt.title("PCA - Student Data Visualization")
plt.xlabel("Principal Component 1")
plt.ylabel("Principal Component 2")

plt.tight_layout()
plt.savefig("pca_visualization.png")
plt.show()

print("\nPCA visualization saved.")
