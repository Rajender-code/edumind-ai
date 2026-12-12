
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score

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

models = {
    "Underfitting - Shallow Tree": DecisionTreeClassifier(
        max_depth=1,
        random_state=42
    ),

    "Balanced Tree": DecisionTreeClassifier(
        max_depth=4,
        min_samples_split=10,
        random_state=42
    ),

    "Overfitting - Deep Tree": DecisionTreeClassifier(
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
        random_state=42
    )
}

print("\n========== OVERFITTING VS UNDERFITTING ==========")

for name, model in models.items():

    model.fit(X_train, y_train)

    train_predictions = model.predict(X_train)
    test_predictions = model.predict(X_test)

    train_accuracy = accuracy_score(
        y_train,
        train_predictions
    )

    test_accuracy = accuracy_score(
        y_test,
        test_predictions
    )

    print(f"\n{name}")
    print("Training Accuracy:", round(train_accuracy, 4))
    print("Testing Accuracy:", round(test_accuracy, 4))
    print("Performance Gap:", round(
        train_accuracy - test_accuracy, 4
    ))
