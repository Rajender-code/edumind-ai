
import pandas as pd

data = {
    "student_id": range(101, 111),
    "quiz_score": [
        45, 55, 60, 65, 70,
        75, 80, 85, 90, 500
    ]
}

df = pd.DataFrame(data)

Q1 = df["quiz_score"].quantile(0.25)
Q3 = df["quiz_score"].quantile(0.75)

IQR = Q3 - Q1

lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

# Method 1: Keep original data
original = df.copy()

# Method 2: Remove outliers
filtered = df[
    (df["quiz_score"] >= lower_bound)
    & (df["quiz_score"] <= upper_bound)
].copy()

# Method 3: Cap outliers
capped = df.copy()

capped["quiz_score"] = capped["quiz_score"].clip(
    lower=lower_bound,
    upper=upper_bound
)

print("\n========== ORIGINAL DATA ==========")
print(original)

print("\n========== OUTLIERS REMOVED ==========")
print(filtered)

print("\n========== OUTLIERS CAPPED ==========")
print(capped)

print("\n========== COMPARISON ==========")

results = pd.DataFrame({
    "Method": [
        "Original",
        "Outliers Removed",
        "Outliers Capped"
    ],
    "Record Count": [
        len(original),
        len(filtered),
        len(capped)
    ],
    "Average Score": [
        original["quiz_score"].mean(),
        filtered["quiz_score"].mean(),
        capped["quiz_score"].mean()
    ],
    "Maximum Score": [
        original["quiz_score"].max(),
        filtered["quiz_score"].max(),
        capped["quiz_score"].max()
    ]
})

print(results.to_string(index=False))
