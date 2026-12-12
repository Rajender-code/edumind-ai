
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

np.random.seed(42)

n = 1000

df = pd.DataFrame({
    "quiz_score": np.random.randint(20, 101, n),
    "attempts": np.random.randint(1, 7, n),
    "lesson_completion": np.random.randint(20, 101, n),
    "skill_proficiency": np.random.randint(20, 101, n)
})

risk_score = (
    0.45 * (100 - df["quiz_score"]) / 100
    + 0.25 * (100 - df["lesson_completion"]) / 100
    + 0.20 * (100 - df["skill_proficiency"]) / 100
    + 0.10 * (df["attempts"] - 1) / 5
)

probability = 1 / (1 + np.exp(-10 * (risk_score - 0.45)))

df["needs_practice"] = (
    np.random.random(n) < probability
).astype(int)

X = df.drop(columns="needs_practice")
y = df["needs_practice"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

model = DecisionTreeClassifier(
    max_depth=4,
    min_samples_split=10,
    random_state=42
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)

print("\n========== DECISION TREE RESULTS ==========")

print("Accuracy:", accuracy_score(y_test, predictions))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

print("\nClassification Report:")
print(classification_report(y_test, predictions))

print("\n========== DECISION TREE RULES ==========")

rules = export_text(
    model,
    feature_names=list(X.columns)
)

print(rules)

print("\n========== FEATURE IMPORTANCE ==========")

importance = pd.DataFrame({
    "Feature": X.columns,
    "Importance": model.feature_importances_
}).sort_values(
    by="Importance",
    ascending=False
)

print(importance.to_string(index=False))
