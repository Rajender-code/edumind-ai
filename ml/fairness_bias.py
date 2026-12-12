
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
    confusion_matrix
)

np.random.seed(42)

# ==========================================
# 1. GENERATE SYNTHETIC STUDENT DATA
# ==========================================

n = 2000

data = pd.DataFrame({
    "student_id": range(1001, 1001 + n),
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

# ==========================================
# 2. CREATE STUDY GROUPS
# ==========================================

data["study_group"] = np.where(
    data["study_hours"] < 5,
    "Lower study hours",
    "Higher study hours"
)

print("\n========== DATA DISTRIBUTION ==========")
print(data["needs_practice"].value_counts())
print(
    "Positive class percentage:",
    round(data["needs_practice"].mean() * 100, 2),
    "%"
)

# ==========================================
# 3. PREPARE TRAINING AND TEST DATA
# ==========================================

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

test_groups = data.loc[X_test.index, "study_group"]

# ==========================================
# 4. TRAIN BALANCED MODEL
# ==========================================

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ))
])

model.fit(X_train, y_train)

predictions = model.predict(X_test)

# ==========================================
# 5. OVERALL MODEL PERFORMANCE
# ==========================================

print("\n========== BALANCED MODEL PERFORMANCE ==========")

print("Accuracy:",
      round(accuracy_score(y_test, predictions), 4))

print("Precision:",
      round(precision_score(
          y_test, predictions, zero_division=0
      ), 4))

print("Recall:",
      round(recall_score(
          y_test, predictions, zero_division=0
      ), 4))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

print("Predicted positive cases:", int(predictions.sum()))

# ==========================================
# 6. GROUP-WISE FAIRNESS EVALUATION
# ==========================================

results = pd.DataFrame({
    "actual": y_test,
    "predicted": predictions,
    "study_group": test_groups
})

group_metrics = []

print("\n========== GROUP-WISE FAIRNESS ==========")

for group in sorted(results["study_group"].unique()):

    group_data = results[
        results["study_group"] == group
    ]

    actual = group_data["actual"]
    predicted = group_data["predicted"]

    tn, fp, fn, tp = confusion_matrix(
        actual,
        predicted,
        labels=[0, 1]
    ).ravel()

    accuracy = accuracy_score(actual, predicted)

    precision = precision_score(
        actual, predicted, zero_division=0
    )

    recall = recall_score(
        actual, predicted, zero_division=0
    )

    fpr = fp / (fp + tn) if (fp + tn) else 0

    group_metrics.append({
        "study_group": group,
        "students": len(group_data),
        "actual_positive": int(actual.sum()),
        "predicted_positive": int(predicted.sum()),
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "false_positive_rate": fpr
    })

    print(f"\nGroup: {group}")
    print("Students:", len(group_data))
    print("Actual positive:", int(actual.sum()))
    print("Predicted positive:", int(predicted.sum()))
    print("Accuracy:", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall / TPR:", round(recall, 4))
    print("False Positive Rate:", round(fpr, 4))

# ==========================================
# 7. COMPARE GROUP DIFFERENCES
# ==========================================

metrics_df = pd.DataFrame(group_metrics)

print("\n========== GROUP DIFFERENCES ==========")

for metric in [
    "accuracy",
    "precision",
    "recall",
    "false_positive_rate"
]:

    difference = (
        metrics_df[metric].max()
        - metrics_df[metric].min()
    )

    print(
        f"{metric} difference:",
        round(difference, 4)
    )

# ==========================================
# 8. SAVE REPORT
# ==========================================

metrics_df.to_csv(
    "fairness_bias_report.csv",
    index=False
)

print("\nUpdated report saved: fairness_bias_report.csv")
print("\nFairness and bias evaluation completed successfully.")
