
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

np.random.seed(42)

n = 1000

df = pd.DataFrame({
    "quiz_score": np.random.randint(20, 101, n),
    "lesson_completion": np.random.randint(20, 101, n),
    "attempts": np.random.randint(1, 7, n)
})

risk_score = (
    0.45 * (100 - df["quiz_score"]) / 100
    + 0.35 * (100 - df["lesson_completion"]) / 100
    + 0.20 * (df["attempts"] - 1) / 5
)

df["needs_practice"] = (risk_score > 0.45).astype(int)

# Deliberately create a leaked feature.
# This directly reveals the target.
df["leaked_target"] = df["needs_practice"]

X = df.drop(columns="needs_practice")
y = df["needs_practice"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Model with legitimate features only
safe_features = [
    "quiz_score",
    "lesson_completion",
    "attempts"
]

safe_model = LogisticRegression(max_iter=1000)
safe_model.fit(X_train[safe_features], y_train)

safe_predictions = safe_model.predict(X_test[safe_features])

# Model with deliberately leaked information
leaky_model = LogisticRegression(max_iter=1000)
leaky_model.fit(X_train, y_train)

leaky_predictions = leaky_model.predict(X_test)

print("\n========== DATA LEAKAGE DEMONSTRATION ==========")

print(
    "Accuracy without leakage:",
    accuracy_score(y_test, safe_predictions)
)

print(
    "Accuracy with leaked feature:",
    accuracy_score(y_test, leaky_predictions)
)
