
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

np.random.seed(42)

# Generate a simulated student dataset
n = 1000

df = pd.DataFrame({
    "study_hours": np.random.uniform(1, 10, n),
    "attendance": np.random.uniform(40, 100, n),
    "previous_score": np.random.uniform(20, 95, n),
    "assignment_completion": np.random.uniform(30, 100, n)
})

# Generate a simulated target score
noise = np.random.normal(0, 5, n)

df["final_score"] = (
    3.0 * df["study_hours"]
    + 0.20 * df["attendance"]
    + 0.35 * df["previous_score"]
    + 0.15 * df["assignment_completion"]
    + noise
).clip(0, 100)

X = df.drop(columns="final_score")
y = df["final_score"]

# Split dataset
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

    "Random Forest Regressor": RandomForestRegressor(
        n_estimators=200,
        max_depth=8,
        random_state=42
    )
}

print("\n========== REGRESSION MODEL COMPARISON ==========")

for name, model in models.items():

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)

    rmse = np.sqrt(mean_squared_error(y_test, predictions))

    r2 = r2_score(y_test, predictions)

    print(f"\n{name}")
    print("MAE:", round(mae, 3))
    print("RMSE:", round(rmse, 3))
    print("R2 Score:", round(r2, 3))

# Example prediction using Linear Regression
sample_student = pd.DataFrame([{
    "study_hours": 6.0,
    "attendance": 85.0,
    "previous_score": 70.0,
    "assignment_completion": 80.0
}])

linear_model = models["Linear Regression"]

predicted_score = linear_model.predict(sample_student)[0]

print("\n========== NEW STUDENT PREDICTION ==========")
print("Predicted final score:", round(predicted_score, 2))
