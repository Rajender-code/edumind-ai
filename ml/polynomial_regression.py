
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

np.random.seed(42)

# Generate sample data
study_hours = np.random.uniform(1, 10, 1000)

# Nonlinear relationship
scores = (
    15
    + 12 * study_hours
    - 0.8 * study_hours ** 2
    + np.random.normal(0, 5, 1000)
)

scores = np.clip(scores, 0, 100)

X = study_hours.reshape(-1, 1)
y = scores

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

models = {
    "Linear Regression": Pipeline([
        ("scaler", StandardScaler()),
        ("model", LinearRegression())
    ]),

    "Polynomial Regression": Pipeline([
        ("polynomial", PolynomialFeatures(degree=2, include_bias=False)),
        ("scaler", StandardScaler()),
        ("model", LinearRegression())
    ])
}

print("\n========== POLYNOMIAL REGRESSION COMPARISON ==========")

for name, model in models.items():

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print(f"\n{name}")
    print("MAE:", round(
        mean_absolute_error(y_test, predictions), 3
    ))
    print("RMSE:", round(
        np.sqrt(mean_squared_error(y_test, predictions)), 3
    ))
    print("R2 Score:", round(
        r2_score(y_test, predictions), 3
    ))
