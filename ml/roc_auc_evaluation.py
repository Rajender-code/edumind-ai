
import pandas as pd

from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    roc_auc_score,
    average_precision_score,
    roc_curve,
    precision_recall_curve,
    classification_report,
    confusion_matrix
)

# Generate imbalanced classification dataset
X, y = make_classification(
    n_samples=2000,
    n_features=6,
    n_informative=4,
    n_redundant=1,
    weights=[0.90, 0.10],
    flip_y=0.02,
    random_state=42
)

# Separate training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Build ML pipeline
model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ))
])

# Train model
model.fit(X_train, y_train)

# Get probability scores, not class predictions
probabilities = model.predict_proba(X_test)[:, 1]

# Evaluate ROC-AUC and PR-AUC
roc_auc = roc_auc_score(y_test, probabilities)
pr_auc = average_precision_score(y_test, probabilities)

print("\n========== ROC-AUC AND PR-AUC ==========")
print("ROC-AUC:", round(roc_auc, 3))
print("Average Precision (PR-AUC):", round(pr_auc, 3))

# Evaluate at default threshold
predictions = (probabilities >= 0.5).astype(int)

print("\n========== CONFUSION MATRIX ==========")
print(confusion_matrix(y_test, predictions))

print("\n========== CLASSIFICATION REPORT ==========")
print(classification_report(
    y_test,
    predictions,
    zero_division=0
))

# ROC curve coordinates
fpr, tpr, roc_thresholds = roc_curve(
    y_test,
    probabilities
)

# Precision-recall curve coordinates
precision, recall, pr_thresholds = precision_recall_curve(
    y_test,
    probabilities
)

print("\nROC curve points:", len(fpr))
print("Precision-recall curve points:", len(precision))
