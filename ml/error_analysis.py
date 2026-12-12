
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    accuracy_score
)

# ==========================================
# 1. GENERATE SYNTHETIC STUDENT DATA
# ==========================================

np.random.seed(42)

n = 1000

data = pd.DataFrame({
    "student_id": range(1001, 1001 + n),
    "quiz_score": np.random.randint(20, 101, n),
    "lesson_completion": np.random.randint(20, 101, n),
    "skill_proficiency": np.random.randint(20, 101, n),
    "attempts": np.random.randint(1, 10, n)
})

# Generate probability of needing practice
risk_score = (
    (100 - data["quiz_score"]) * 0.035
    + (100 - data["lesson_completion"]) * 0.025
    + (100 - data["skill_proficiency"]) * 0.025
    + data["attempts"] * 0.30
)

probability = 1 / (1 + np.exp(-(risk_score - 7.5)))

data["needs_practice"] = np.random.binomial(
    1, probability
)

# ==========================================
# 2. PREPARE FEATURES AND TARGET
# ==========================================

X = data[
    [
        "quiz_score",
        "lesson_completion",
        "skill_proficiency",
        "attempts"
    ]
]

y = data["needs_practice"]

X_train, X_test, y_train, y_test, id_train, id_test = (
    train_test_split(
        X,
        y,
        data["student_id"],
        test_size=0.20,
        random_state=42,
        stratify=y
    )
)

# ==========================================
# 3. TRAIN MODEL
# ==========================================

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(max_iter=1000))
])

model.fit(X_train, y_train)

# ==========================================
# 4. PREDICTIONS
# ==========================================

predictions = model.predict(X_test)
probabilities = model.predict_proba(X_test)[:, 1]

print("\n========== MODEL PERFORMANCE ==========")

print("Accuracy:", round(
    accuracy_score(y_test, predictions), 4
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    zero_division=0
))

# ==========================================
# 5. IDENTIFY INCORRECT PREDICTIONS
# ==========================================

results = X_test.copy()

results["student_id"] = id_test.values
results["actual"] = y_test.values
results["predicted"] = predictions
results["probability"] = probabilities

false_positives = results[
    (results["actual"] == 0)
    & (results["predicted"] == 1)
]

false_negatives = results[
    (results["actual"] == 1)
    & (results["predicted"] == 0)
]

print("\n========== ERROR ANALYSIS ==========")

print("False Positives:", len(false_positives))
print("False Negatives:", len(false_negatives))

print("\n--- False Positive Examples ---")
print(false_positives.head(10).to_string(index=False))

print("\n--- False Negative Examples ---")
print(false_negatives.head(10).to_string(index=False))

# ==========================================
# 6. SAVE ERROR REPORT
# ==========================================

errors = results[
    results["actual"] != results["predicted"]
].copy()

errors["error_type"] = np.where(
    errors["actual"] == 0,
    "False Positive",
    "False Negative"
)

errors.to_csv("error_analysis_report.csv", index=False)

print("\nError report saved: error_analysis_report.csv")
print("\nError analysis completed successfully.")
