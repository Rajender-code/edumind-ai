
import numpy as np
import pandas as pd

from scipy.special import expit
from scipy.stats import ks_2samp

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)


# ==========================================
# 1. GENERATE TWO PERIODS OF STUDENT DATA
# ==========================================

rng = np.random.default_rng(42)

historical_size = 2000
recent_size = 1000


def generate_features(size):

    return pd.DataFrame({
        "quiz_score": np.clip(
            rng.normal(65, 12, size), 0, 100
        ),
        "lesson_completion": np.clip(
            rng.normal(70, 15, size), 0, 100
        ),
        "skill_proficiency": np.clip(
            rng.normal(60, 14, size), 0, 100
        ),
        "study_hours": np.clip(
            rng.normal(5, 2, size), 0, 15
        ),
        "attempts": rng.integers(1, 8, size)
    })


historical_data = generate_features(historical_size)
recent_data = generate_features(recent_size)


# ==========================================
# 2. CREATE HISTORICAL TARGET RELATIONSHIP
# ==========================================

def standardize_features(data):

    return pd.DataFrame({
        "quiz": (data["quiz_score"] - 65) / 12,
        "completion": (data["lesson_completion"] - 70) / 15,
        "skill": (data["skill_proficiency"] - 60) / 14,
        "study": (data["study_hours"] - 5) / 2,
        "attempts": (data["attempts"] - 4) / 2
    })


historical_z = standardize_features(historical_data)

historical_logits = (
    -0.4
    - 1.0 * historical_z["quiz"]
    - 0.8 * historical_z["completion"]
    - 0.7 * historical_z["skill"]
    + 0.2 * historical_z["study"]
    + 0.1 * historical_z["attempts"]
)

historical_probabilities = expit(historical_logits)

historical_data["needs_practice"] = rng.binomial(
    1,
    historical_probabilities
)


# ==========================================
# 3. CREATE CHANGED RECENT RELATIONSHIP
# ==========================================

recent_z = standardize_features(recent_data)

# Concept drift:
# Quiz score and skill proficiency now have
# changed relationships with the target.

recent_logits = (
    -0.4
    + 1.0 * recent_z["quiz"]
    - 0.8 * recent_z["completion"]
    + 0.7 * recent_z["skill"]
    + 0.2 * recent_z["study"]
    + 0.1 * recent_z["attempts"]
)

recent_probabilities = expit(recent_logits)

recent_data["needs_practice"] = rng.binomial(
    1,
    recent_probabilities
)


# ==========================================
# 4. DATASET INFORMATION
# ==========================================

feature_columns = [
    "quiz_score",
    "lesson_completion",
    "skill_proficiency",
    "study_hours",
    "attempts"
]

print("\n========== DATASET INFORMATION ==========")

print("Historical records:", len(historical_data))
print("Recent records:", len(recent_data))

print(
    "\nHistorical positive rate:",
    f"{historical_data['needs_practice'].mean():.2%}"
)

print(
    "Recent positive rate:",
    f"{recent_data['needs_practice'].mean():.2%}"
)


# ==========================================
# 5. CHECK FEATURE DISTRIBUTION CHANGES
# ==========================================

print("\n========== FEATURE DISTRIBUTION CHECK ==========")

feature_results = []

for feature in feature_columns:

    statistic, p_value = ks_2samp(
        historical_data[feature],
        recent_data[feature]
    )

    drift = p_value < 0.05

    feature_results.append({
        "feature": feature,
        "historical_mean": historical_data[feature].mean(),
        "recent_mean": recent_data[feature].mean(),
        "ks_statistic": statistic,
        "p_value": p_value,
        "feature_drift": drift
    })

    print(f"\nFeature: {feature}")
    print(
        f"Historical mean: "
        f"{historical_data[feature].mean():.2f}"
    )
    print(
        f"Recent mean: "
        f"{recent_data[feature].mean():.2f}"
    )
    print(f"KS statistic: {statistic:.4f}")
    print(f"P-value: {p_value:.6f}")
    print("Feature drift:", "YES" if drift else "NO")


# ==========================================
# 6. TRAIN MODEL ON HISTORICAL DATA
# ==========================================

X = historical_data[feature_columns]
y = historical_data["needs_practice"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        max_iter=1000
    ))
])

model.fit(X_train, y_train)


# ==========================================
# 7. EVALUATION FUNCTION
# ==========================================

def evaluate_model(model, X, y, dataset_name):

    predictions = model.predict(X)

    results = {
        "dataset": dataset_name,
        "accuracy": accuracy_score(y, predictions),
        "precision": precision_score(
            y, predictions, zero_division=0
        ),
        "recall": recall_score(
            y, predictions, zero_division=0
        ),
        "f1": f1_score(
            y, predictions, zero_division=0
        )
    }

    print(f"\n========== {dataset_name.upper()} RESULTS ==========")

    print(f"Accuracy:  {results['accuracy']:.4f}")
    print(f"Precision: {results['precision']:.4f}")
    print(f"Recall:    {results['recall']:.4f}")
    print(f"F1 Score:  {results['f1']:.4f}")

    print("\nConfusion Matrix:")
    print(confusion_matrix(y, predictions))

    return results


# ==========================================
# 8. COMPARE HISTORICAL AND RECENT PERFORMANCE
# ==========================================

historical_results = evaluate_model(
    model,
    X_test,
    y_test,
    "historical test"
)

recent_results = evaluate_model(
    model,
    recent_data[feature_columns],
    recent_data["needs_practice"],
    "recent data"
)


# ==========================================
# 9. DETECT PERFORMANCE CHANGE
# ==========================================

print("\n========== CONCEPT DRIFT ANALYSIS ==========")

f1_change = (
    recent_results["f1"]
    - historical_results["f1"]
)

print(f"Historical F1: {historical_results['f1']:.4f}")
print(f"Recent F1:     {recent_results['f1']:.4f}")
print(f"F1 change:     {f1_change:.4f}")

if f1_change < -0.05:
    print("WARNING: Model performance has deteriorated.")
else:
    print("No major F1 deterioration detected.")


# ==========================================
# 10. SAVE REPORTS
# ==========================================

feature_report = pd.DataFrame(feature_results)

feature_report.to_csv(
    "concept_drift_feature_report.csv",
    index=False
)

performance_report = pd.DataFrame([
    historical_results,
    recent_results
])

performance_report.to_csv(
    "concept_drift_performance_report.csv",
    index=False
)

print("\nFeature report saved:")
print("concept_drift_feature_report.csv")

print("\nPerformance report saved:")
print("concept_drift_performance_report.csv")

print("\nConcept drift detection completed successfully.")
