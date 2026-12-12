
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)
from scipy.stats import ks_2samp


# ==========================================
# 1. GENERATE HISTORICAL STUDENT DATA
# ==========================================

np.random.seed(42)

historical_size = 1500
recent_size = 500


def generate_student_data(size, recent=False):

    if recent:
        quiz_mean = 48
        completion_mean = 55
        proficiency_mean = 45
        study_mean = 3.5
    else:
        quiz_mean = 70
        completion_mean = 75
        proficiency_mean = 68
        study_mean = 6

    quiz_score = np.clip(
        np.random.normal(quiz_mean, 12, size),
        0, 100
    )

    lesson_completion = np.clip(
        np.random.normal(completion_mean, 15, size),
        0, 100
    )

    skill_proficiency = np.clip(
        np.random.normal(proficiency_mean, 14, size),
        0, 100
    )

    study_hours = np.clip(
        np.random.normal(study_mean, 2, size),
        0, 15
    )

    attempts = np.random.randint(1, 8, size)

    risk_score = (
        (100 - quiz_score) * 0.35
        + (100 - lesson_completion) * 0.25
        + (100 - skill_proficiency) * 0.25
        - study_hours * 1.5
        + attempts
    )

    probability = 1 / (
        1 + np.exp(-(risk_score - 38) / 12)
    )

    needs_practice = np.random.binomial(
        1,
        probability
    )

    return pd.DataFrame({
        "quiz_score": quiz_score,
        "lesson_completion": lesson_completion,
        "skill_proficiency": skill_proficiency,
        "study_hours": study_hours,
        "attempts": attempts,
        "needs_practice": needs_practice
    })


historical_data = generate_student_data(
    historical_size,
    recent=False
)

recent_data = generate_student_data(
    recent_size,
    recent=True
)


# ==========================================
# 2. DATASET INFORMATION
# ==========================================

print("\n========== DATASET INFORMATION ==========")

print("Historical records:", len(historical_data))
print("Recent records:", len(recent_data))

print("\nHistorical target distribution:")
print(historical_data["needs_practice"].value_counts())

print("\nRecent target distribution:")
print(recent_data["needs_practice"].value_counts())


# ==========================================
# 3. FEATURE DISTRIBUTION DRIFT
# ==========================================

feature_columns = [
    "quiz_score",
    "lesson_completion",
    "skill_proficiency",
    "study_hours",
    "attempts"
]

drift_results = []

print("\n========== FEATURE DRIFT DETECTION ==========")

for feature in feature_columns:

    historical_values = historical_data[feature]
    recent_values = recent_data[feature]

    statistic, p_value = ks_2samp(
        historical_values,
        recent_values
    )

    drift_detected = p_value < 0.05

    drift_results.append({
        "feature": feature,
        "historical_mean": historical_values.mean(),
        "recent_mean": recent_values.mean(),
        "ks_statistic": statistic,
        "p_value": p_value,
        "drift_detected": drift_detected
    })

    print(f"\nFeature: {feature}")
    print(
        f"Historical mean: "
        f"{historical_values.mean():.2f}"
    )
    print(
        f"Recent mean: "
        f"{recent_values.mean():.2f}"
    )
    print(f"KS statistic: {statistic:.4f}")
    print(f"P-value: {p_value:.6f}")

    print(
        "Drift detected:",
        "YES" if drift_detected else "NO"
    )


# ==========================================
# 4. TRAIN MODEL ON HISTORICAL DATA
# ==========================================

X_historical = historical_data[feature_columns]
y_historical = historical_data["needs_practice"]

X_train, X_test, y_train, y_test = train_test_split(
    X_historical,
    y_historical,
    test_size=0.20,
    stratify=y_historical,
    random_state=42
)

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        class_weight="balanced",
        max_iter=1000
    ))
])

model.fit(X_train, y_train)


# ==========================================
# 5. EVALUATE HISTORICAL TEST PERFORMANCE
# ==========================================

historical_predictions = model.predict(X_test)

historical_f1 = f1_score(
    y_test,
    historical_predictions,
    zero_division=0
)

historical_accuracy = accuracy_score(
    y_test,
    historical_predictions
)


# ==========================================
# 6. EVALUATE RECENT DATA PERFORMANCE
# ==========================================

X_recent = recent_data[feature_columns]
y_recent = recent_data["needs_practice"]

recent_predictions = model.predict(X_recent)

recent_f1 = f1_score(
    y_recent,
    recent_predictions,
    zero_division=0
)

recent_accuracy = accuracy_score(
    y_recent,
    recent_predictions
)


# ==========================================
# 7. PERFORMANCE DRIFT
# ==========================================

print("\n========== MODEL PERFORMANCE COMPARISON ==========")

print(f"Historical accuracy: {historical_accuracy:.4f}")
print(f"Recent accuracy:     {recent_accuracy:.4f}")

print(f"Historical F1: {historical_f1:.4f}")
print(f"Recent F1:     {recent_f1:.4f}")

f1_change = recent_f1 - historical_f1

print(f"\nF1 change: {f1_change:.4f}")

if f1_change < -0.05:
    print("Performance warning: F1 has decreased by more than 0.05.")
else:
    print("No large F1 decrease based on the selected threshold.")


# ==========================================
# 8. SAVE DRIFT REPORT
# ==========================================

drift_report = pd.DataFrame(drift_results)

drift_report.to_csv(
    "model_drift_feature_report.csv",
    index=False
)

performance_report = pd.DataFrame([
    {
        "dataset": "historical_test",
        "accuracy": historical_accuracy,
        "f1": historical_f1
    },
    {
        "dataset": "recent",
        "accuracy": recent_accuracy,
        "f1": recent_f1
    }
])

performance_report.to_csv(
    "model_drift_performance_report.csv",
    index=False
)

print("\nFeature report saved: model_drift_feature_report.csv")
print("Performance report saved: model_drift_performance_report.csv")

print("\nModel drift detection completed successfully.")
