# train_model.py
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

# -----------------------------
# Load extracted features
# -----------------------------
CSV_PATH = "features_combined.csv"

df = pd.read_csv(CSV_PATH)

# Map labels
df["label"] = df["label"].map({"YES": 1, "NO": 0})

# Automatically select feature columns
feature_cols = [c for c in df.columns if c not in ["filename", "label"]]

print("✅ Features used for training:")
for c in feature_cols:
    print(" -", c)

X = df[feature_cols]
y = df["label"]

# -----------------------------
# Train-test split
# -----------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# -----------------------------
# Train model
# -----------------------------
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=6,
    random_state=42
)

model.fit(X_train, y_train)

# -----------------------------
# Evaluate
# -----------------------------
y_pred = model.predict(X_test)
print("\n📊 Classification Report:\n")
print(classification_report(y_test, y_pred, target_names=["NO", "YES"]))

# -----------------------------
# Save model
# -----------------------------
joblib.dump(model, "model.joblib")
print("\n✅ Model saved as model.joblib")
