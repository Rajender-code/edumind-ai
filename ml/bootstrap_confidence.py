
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

# ==========================================
# 2. SPLIT DATA
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# ==========================================
# 3. TRAIN MODEL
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
# 4. ORIGINAL PERFORMANCE
# ==========================================

print("\n========== ORIGINAL TEST PERFORMANCE ==========")

original_accuracy = accuracy_score(y_test, predictions)
original_precision = precision_score(
    y_test, predictions, zero_division=0
)
original_recall = recall_score(
    y_test, predictions, zero_division=0
)
original_f1 = f1_score(
    y_test, predictions, zero_division=0
)

print("Accuracy:", round(original_accuracy, 4))
print("Precision:", round(original_precision, 4))
print("Recall:", round(original_recall, 4))
print("F1 Score:", round(original_f1, 4))

# ==========================================
# 5. BOOTSTRAP SAMPLING
# ==========================================

rng = np.random.default_rng(42)

bootstrap_iterations = 1000

metrics = {
    "accuracy": [],
    "precision": [],
    "recall": [],
    "f1": []
}

y_true = np.asarray(y_test)
y_pred = np.asarray(predictions)

for i in range(bootstrap_iterations):

    indices = rng.choice(
        len(y_true),
        size=len(y_true),
        replace=True
    )

    sampled_true = y_true[indices]
    sampled_pred = y_pred[indices]

    # Skip samples containing only one actual class.
    if len(np.unique(sampled_true)) < 2:
        continue

    metrics["accuracy"].append(
        accuracy_score(sampled_true, sampled_pred)
    )

    metrics["precision"].append(
        precision_score(
            sampled_true,
            sampled_pred,
            zero_division=0
        )
    )

    metrics["recall"].append(
        recall_score(
            sampled_true,
            sampled_pred,
            zero_division=0
        )
    )

    metrics["f1"].append(
        f1_score(
            sampled_true,
            sampled_pred,
            zero_division=0
        )
    )

# ==========================================
# 6. CALCULATE 95% CONFIDENCE INTERVALS
# ==========================================

print("\n========== 95% BOOTSTRAP CONFIDENCE INTERVALS ==========")

report = []

original_values = {
    "accuracy": original_accuracy,
    "precision": original_precision,
    "recall": original_recall,
    "f1": original_f1
}

for metric, values in metrics.items():

    lower = np.percentile(values, 2.5)
    upper = np.percentile(values, 97.5)

    print(f"\n{metric.upper()}")
    print("Original:", round(original_values[metric], 4))
    print("Lower 95% bound:", round(lower, 4))
    print("Upper 95% bound:", round(upper, 4))

    report.append({
        "metric": metric,
        "original_score": original_values[metric],
        "lower_95": lower,
        "upper_95": upper,
        "valid_bootstrap_samples": len(values)
    })

# ==========================================
# 7. SAVE REPORT
# ==========================================

report_df = pd.DataFrame(report)

report_df.to_csv(
    "bootstrap_confidence_report.csv",
    index=False
)

print("\nReport saved: bootstrap_confidence_report.csv")
print("\nBootstrap confidence interval analysis completed successfully.")
