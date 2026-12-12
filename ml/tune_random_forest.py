
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report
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

parameter_grid = {
    "n_estimators": [100, 200],
    "max_depth": [4, 6, None],
    "min_samples_split": [2, 10],
    "min_samples_leaf": [1, 5]
}

grid_search = GridSearchCV(
    estimator=RandomForestClassifier(random_state=42),
    param_grid=parameter_grid,
    cv=5,
    scoring="f1",
    n_jobs=-1
)

grid_search.fit(X_train, y_train)

best_model = grid_search.best_estimator_

predictions = best_model.predict(X_test)

print("\n========== BEST RANDOM FOREST PARAMETERS ==========")
print(grid_search.best_params_)

print("\nBest cross-validation F1:", grid_search.best_score_)

print("\n========== TEST RESULTS ==========")
print("Accuracy:", accuracy_score(y_test, predictions))
print("Precision:", precision_score(y_test, predictions))
print("Recall:", recall_score(y_test, predictions))
print("F1 Score:", f1_score(y_test, predictions))

print("\n========== CLASSIFICATION REPORT ==========")
print(classification_report(y_test, predictions))
