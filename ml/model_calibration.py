
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.calibration import (
    calibration_curve,
    CalibratedClassifierCV
)
from sklearn.metrics import brier_score_loss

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

base_model = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LogisticRegression(max_iter=1000))
])

# Fit the original model
base_model.fit(X_train, y_train)

original_probabilities = base_model.predict_proba(X_test)[:, 1]

# Calibrate using training data only
calibrated_model = CalibratedClassifierCV(
    estimator=base_model,
    method="sigmoid",
    cv=5
)

calibrated_model.fit(X_train, y_train)

calibrated_probabilities = calibrated_model.predict_proba(X_test)[:, 1]

# Compare Brier scores
original_brier = brier_score_loss(
    y_test,
    original_probabilities
)

calibrated_brier = brier_score_loss(
    y_test,
    calibrated_probabilities
)

print("\n========== MODEL CALIBRATION ==========")

print("Original Brier score:", round(original_brier, 4))
print("Calibrated Brier score:", round(calibrated_brier, 4))

# Calibration curves
actual_original, predicted_original = calibration_curve(
    y_test,
    original_probabilities,
    n_bins=10
)

actual_calibrated, predicted_calibrated = calibration_curve(
    y_test,
    calibrated_probabilities,
    n_bins=10
)

plt.figure(figsize=(8, 6))

plt.plot(
    predicted_original,
    actual_original,
    marker="o",
    label="Original model"
)

plt.plot(
    predicted_calibrated,
    actual_calibrated,
    marker="s",
    label="Calibrated model"
)

plt.plot([0, 1], [0, 1], linestyle="--", label="Perfect calibration")

plt.xlabel("Mean predicted probability")
plt.ylabel("Fraction of positive observations")
plt.title("Model Calibration Curve")
plt.legend()
plt.tight_layout()

plt.savefig("model_calibration.png")
plt.show()

print("\nCalibration visualization saved.")
print("\nModel calibration completed successfully.")
