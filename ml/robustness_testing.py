
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

# ==========================================
# 1. GENERATE SYNTHETIC STUDENT DATA
# ==========================================

np.random.seed(42)

n = 2000

data = pd.DataFrame({
    "quiz_score": np.random.randint(20, 101, n),
    "lesson_completion": np.random.randint(20, 101, n),
    "skill_proficiency": np.random.randint(20, 101, n),
    "study_hours": np.random.uniform(0, 10, n),
    "attempts": np.random.randint(1, 10, n)
})

risk_score = (
    (100 - data["quiz_score"]) * 0.035
    + (100 - data["lesson_completion"]) * 0.025
    + (100 - data["skill_proficiency"]) * 0.025
    - data["study_hours"] * 0.20
    + data["attempts"] * 0.30
)

probability = 1 / (1 + np.exp(-(risk_score - 7.5)))

data["needs_practice"] = np.random.binomial(
    1, probability
)

features = [
    "quiz_score",
    "lesson_completion",
    "skill_proficiency",
    "study_hours",
    "attempts"
]

X = data[features]
y = data["needs_practice"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# ==========================================
# 2. TRAIN ROBUST PIPELINE
# ==========================================

model = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ))
])

model.fit(X_train, y_train)

# ==========================================
# 3. BASELINE PERFORMANCE
# ==========================================

baseline_predictions = model.predict(X_test)

def evaluate(label, actual, predicted):

    print(f"\n--- {label} ---")

    print("Accuracy:",
          round(accuracy_score(actual, predicted), 4))

    print("Precision:",
          round(precision_score(
              actual, predicted, zero_division=0
          ), 4))

    print("Recall:",
          round(recall_score(
              actual, predicted, zero_division=0
          ), 4))

    print("F1 Score:",
          round(f1_score(
              actual, predicted, zero_division=0
          ), 4))

    return {
        "scenario": label,
        "accuracy": accuracy_score(actual, predicted),
        "precision": precision_score(
            actual, predicted, zero_division=0
        ),
        "recall": recall_score(
            actual, predicted, zero_division=0
        ),
        "f1": f1_score(
            actual, predicted, zero_division=0
        )
    }

print("\n========== ROBUSTNESS TESTING ==========")

results = []

results.append(
    evaluate(
        "Baseline",
        y_test,
        baseline_predictions
    )
)

# ==========================================
# 4. TEST WITH MISSING VALUES
# ==========================================

missing_data = X_test.copy()

missing_data.iloc[::10, 0] = np.nan
missing_data.iloc[::10, 2] = np.nan

missing_predictions = model.predict(missing_data)

results.append(
    evaluate(
        "Missing Values",
        y_test,
        missing_predictions
    )
)

# ==========================================
# 5. TEST WITH RANDOM NOISE
# ==========================================

noisy_data = X_test.copy()

rng = np.random.default_rng(42)

noise = rng.normal(
    loc=0,
    scale=5,
    size=noisy_data.shape
)

noisy_data = noisy_data + noise

noisy_predictions = model.predict(noisy_data)

results.append(
    evaluate(
        "Random Noise",
        y_test,
        noisy_predictions
    )
)

# ==========================================
# 6. TEST WITH EXTREME INPUTS
# ==========================================

extreme_data = X_test.copy()

extreme_data["quiz_score"] = 500
extreme_data["lesson_completion"] = -100

extreme_predictions = model.predict(extreme_data)

results.append(
    evaluate(
        "Extreme Inputs",
        y_test,
        extreme_predictions
    )
)

# ==========================================
# 7. COMPARE ALL SCENARIOS
# ==========================================

results_df = pd.DataFrame(results)

print("\n========== ROBUSTNESS COMPARISON ==========")

print(
    results_df.round(4).to_string(index=False)
)

results_df.to_csv(
    "robustness_testing_report.csv",
    index=False
)

print("\nReport saved: robustness_testing_report.csv")
print("\nRobustness testing completed successfully.")
