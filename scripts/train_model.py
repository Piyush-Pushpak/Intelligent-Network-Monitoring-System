import os
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib

# -----------------------------
# CREATE MODELS FOLDER
# -----------------------------
os.makedirs("models", exist_ok=True)

# -----------------------------
# LOAD DATA
# -----------------------------
train_path = "data/UNSW_NB15_training-set.csv"

if not os.path.exists(train_path):
    raise FileNotFoundError("❌ Dataset not found in data/ folder")

df = pd.read_csv(train_path)

# -----------------------------
# SELECT FEATURES
# -----------------------------
FEATURES = ["dur", "sbytes", "dbytes", "spkts", "dpkts"]

# -----------------------------
# FILTER NORMAL TRAFFIC ONLY
# -----------------------------
df = df[df["label"] == 0]

# -----------------------------
# CLEAN DATA
# -----------------------------
df = df[FEATURES].dropna()

# Remove negative values if any
for col in FEATURES:
    df = df[df[col] >= 0]

# -----------------------------
# LOG TRANSFORMATION (IMPORTANT)
# -----------------------------
for col in FEATURES:
    df[col] = np.log1p(df[col])

# -----------------------------
# SCALE FEATURES
# -----------------------------
scaler = StandardScaler()
X_scaled = scaler.fit_transform(df)

# -----------------------------
# TRAIN ISOLATION FOREST
# -----------------------------
model = IsolationForest(
    n_estimators=100,
    contamination=0.05,   # 5% anomalies expected
    random_state=42
)

model.fit(X_scaled)

# -----------------------------
# SAVE MODEL & SCALER
# -----------------------------
joblib.dump(model, "models/model.pkl")
joblib.dump(scaler, "models/scaler.pkl")

print("\n✅ Training complete using Isolation Forest.")
print("✔ Model saved to models/model.pkl")
print("✔ Scaler saved to models/scaler.pkl")