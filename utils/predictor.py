import pandas as pd
import joblib
import os
import numpy as np

# -----------------------------
# LOAD MODEL
# -----------------------------
MODEL_PATH = "models/model.pkl"
SCALER_PATH = "models/scaler.pkl"

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError("Model not found. Train first.")

if not os.path.exists(SCALER_PATH):
    raise FileNotFoundError("Scaler not found. Train first.")

model = joblib.load(MODEL_PATH)
scaler = joblib.load(SCALER_PATH)

FEATURES = ["dur", "sbytes", "dbytes", "spkts", "dpkts"]

# -----------------------------
# 5G METRICS
# -----------------------------
def compute_5g_metrics(features):
    dur = features["dur"]
    sbytes = features["sbytes"]
    dbytes = features["dbytes"]
    total_packets = features["spkts"] + features["dpkts"]

    throughput = (sbytes + dbytes) / (dur + 1e-6)
    packet_rate = total_packets / (dur + 1e-6)
    uplink_ratio = sbytes / (dbytes + 1)

    return throughput, packet_rate, uplink_ratio

# -----------------------------
# 5G CONDITION
# -----------------------------
def classify_5g_condition(throughput, packet_rate, ratio):

    if throughput > 1_000_000 and packet_rate > 100:
        return "High Performance (5G Ideal)"
    elif throughput > 500_000:
        return "Moderate Performance"
    elif ratio > 5:
        return "Uplink Dominant (Imbalance)"
    else:
        return "Degraded Performance"

# -----------------------------
# INTERPRETATION
# -----------------------------
def interpret_network(features, status):
    total_packets = features["spkts"] + features["dpkts"]
    sbytes = features["sbytes"]
    dbytes = features["dbytes"]

    if total_packets < 20:
        traffic = "Low"
    elif total_packets < 100:
        traffic = "Moderate"
    else:
        traffic = "High"

    if dbytes == 0:
        quality = "Poor"
    elif sbytes / (dbytes + 1) > 5:
        quality = "Unbalanced"
    else:
        quality = "Good"

    if total_packets == 0:
        fault = "No Data"
    elif dbytes == 0:
        fault = "Packet Loss"
    else:
        fault = "No Fault"

    if status == "Anomaly":
        abnormal = "Yes"
    elif status == "Suspicious":
        abnormal = "Possible"
    else:
        abnormal = "No"

    return traffic, quality, fault, abnormal

# -----------------------------
# MAIN PREDICTION
# -----------------------------
def predict_network(features):
    try:
        if features["sbytes"] == 0 and features["dbytes"] == 0:
            return {"status": "No Traffic"}

        df = pd.DataFrame([features])[FEATURES]

        for col in FEATURES:
            df[col] = np.log1p(df[col])

        X_scaled = scaler.transform(df)

        prediction = model.predict(X_scaled)[0]
        score = model.decision_function(X_scaled)[0]

        confidence = round((1 - abs(score)) * 100, 2)

        # Decision logic
        if prediction == 1:
            if score > 0.2:
                status = "Normal"
            elif score > 0.05:
                status = "Normal"
            else:
                status = "Suspicious"
        else:
            if score < -0.1:
                status = "Anomaly"
            else:
                status = "Suspicious"

        # Interpret basic network
        traffic, quality, fault, abnormal = interpret_network(features, status)

        # 5G metrics
        throughput, packet_rate, ratio = compute_5g_metrics(features)
        condition_5g = classify_5g_condition(throughput, packet_rate, ratio)

        return {
            "status": status,
            "confidence": confidence,
            "traffic": traffic,
            "quality": quality,
            "fault": fault,
            "abnormal": abnormal,
            "throughput": int(throughput),
            "packet_rate": int(packet_rate),
            "uplink_ratio": round(ratio, 2),
            "5g_condition": condition_5g
        }

    except Exception as e:
        return {"status": "Error", "error": str(e)}