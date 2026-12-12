
import pandas as pd

from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    accuracy_score
)

X, y = make_classification(
    n_samples=2000,
    n_features=6,
    n_informative=4,
    n_redundant=1,
    weights=[0.90, 0.10],
    flip_y=0.02,
    random_state=42
)

# 60% training, 20% validation, 20% testing
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y,
    test_size=0.40,
    random_state=42,
    stratify=y
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp,
    test_size=0.50,
    random_state=42,
    stratify=y_temp
)

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ))
])

model.fit(X_train, y_train)

# Get probabilities on validation data
val_probabilities = model.predict_proba(X_val)[:, 1]

results = []

for threshold in [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]:

    predictions = (
        val_probabilities >= threshold
    ).astype(int)

    results.append({
        "threshold": threshold,
        "precision": precision_score(
            y_val, predictions, zero_division=0
        ),
        "recall": recall_score(
            y_val, predictions, zero_division=0
        ),
        "f1": f1_score(
            y_val, predictions, zero_division=0
        )
    })

results_df = pd.DataFrame(results)

print("\n========== VALIDATION THRESHOLD RESULTS ==========")
print(results_df.round(3).to_string(index=False))

# Select threshold using validation F1
best_threshold = results_df.loc[
    results_df["f1"].idxmax(), "threshold"
]

print("\nBest threshold:", best_threshold)

# Evaluate once on untouched test data
test_probabilities = model.predict_proba(X_test)[:, 1]

test_predictions = (
    test_probabilities >= best_threshold
).astype(int)

print("\n========== FINAL TEST RESULTS ==========")
print("Accuracy:", round(
    accuracy_score(y_test, test_predictions), 3
))
print("Precision:", round(
    precision_score(y_test, test_predictions, zero_division=0), 3
))
print("Recall:", round(
    recall_score(y_test, test_predictions, zero_division=0), 3
))
print("F1 Score:", round(
    f1_score(y_test, test_predictions, zero_division=0), 3
))
