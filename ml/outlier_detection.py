
import pandas as pd
import numpy as np

data = {
    "student_id": range(101, 111),
    "quiz_score": [
        45, 55, 60, 65, 70,
        75, 80, 85, 90, 500
    ],
    "lesson_completion": [
        30, 40, 50, 60, 70,
        75, 80, 85, 90, 100
    ]
}

df = pd.DataFrame(data)

print("\n========== ORIGINAL DATA ==========")
print(df)

def detect_outliers(column):

    Q1 = df[column].quantile(0.25)
    Q3 = df[column].quantile(0.75)

    IQR = Q3 - Q1

    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR

    outliers = df[
        (df[column] < lower_bound)
        | (df[column] > upper_bound)
    ]

    print(f"\n========== {column.upper()} ==========")
    print("Q1:", Q1)
    print("Q3:", Q3)
    print("IQR:", IQR)
    print("Lower Bound:", lower_bound)
    print("Upper Bound:", upper_bound)

    print("\nDetected Outliers:")
    print(outliers)

    return outliers

quiz_outliers = detect_outliers("quiz_score")

completion_outliers = detect_outliers("lesson_completion")

print("\n========== OUTLIER SUMMARY ==========")
print("Quiz score outliers:", len(quiz_outliers))
print("Completion outliers:", len(completion_outliers))
