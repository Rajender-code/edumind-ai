
import numpy as np
import pandas as pd

from sklearn.model_selection import (
    train_test_split,
    cross_val_score,
    StratifiedKFold
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

np.random.seed(42)

n = 1000

df = pd.DataFrame({
    "quiz_score": np.random.randint(20, 101, n),
    "lesson_completion": np.random.randint(20, 101, n),
    "study_hours": np.random.uniform(1, 10, n),
    "attempts": np.random.randint(1, 8, n)
})

risk_score = (
    (100 - df["quiz_score"]) * 0.45
    + (100 - df["lesson_completion"]) * 0.35
    + (10 - df["study_hours"]) * 1.5
    + df["attempts"] * 2
)

df["needs_practice"] = (
    risk_score > risk_score.median()
).astype(int)

X = df.drop(columns=["needs_practice"])
y = df["needs_practice"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

pipeline = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LogisticRegression(max_iter=1000))
])

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

scores = cross_val_score(
    pipeline,
    X_train,
    y_train,
    cv=cv,
    scoring="accuracy"
)

print("\n========== CROSS VALIDATION ==========")

for i, score in enumerate(scores, start=1):
    print(f"Fold {i}: {score:.3f}")

print("\nMean CV accuracy:", round(scores.mean(), 3))
print("Standard deviation:", round(scores.std(), 3))

# Final evaluation on untouched test data
pipeline.fit(X_train, y_train)

predictions = pipeline.predict(X_test)

print("\n========== TEST SET EVALUATION ==========")
print("Test accuracy:", round(
    accuracy_score(y_test, predictions), 3
))

print("\nClassification Report:")
print(classification_report(y_test, predictions))

print("\nCross-validation completed successfully.")
