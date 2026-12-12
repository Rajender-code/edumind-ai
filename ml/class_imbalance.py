
import pandas as pd

from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    balanced_accuracy_score,
    confusion_matrix,
    classification_report
)

# Generate an imbalanced sample dataset
X, y = make_classification(
    n_samples=2000,
    n_features=6,
    n_informative=4,
    n_redundant=1,
    weights=[0.90, 0.10],
    flip_y=0.02,
    random_state=42
)

print("========== CLASS DISTRIBUTION ==========")
print(pd.Series(y).value_counts().sort_index())

# Split before training
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

models = {
    "Normal Logistic Regression": Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(max_iter=1000))
    ]),
    "Balanced Logistic Regression": Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(
            max_iter=1000,
            class_weight="balanced"
        ))
    ])
}

for name, model in models.items():

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    print(f"\n========== {name} ==========")

    print("Accuracy:", round(
        accuracy_score(y_test, predictions), 3
    ))

    print("Balanced Accuracy:", round(
        balanced_accuracy_score(y_test, predictions), 3
    ))

    print("Precision:", round(
        precision_score(y_test, predictions, zero_division=0), 3
    ))

    print("Recall:", round(
        recall_score(y_test, predictions, zero_division=0), 3
    ))

    print("F1 Score:", round(
        f1_score(y_test, predictions, zero_division=0), 3
    ))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))
