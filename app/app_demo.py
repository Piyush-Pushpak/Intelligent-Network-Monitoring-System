import sys
import os

# Fix import path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
from utils.predictor import predict_network

# -----------------------------
# CONFIG
# -----------------------------
st.set_page_config(page_title="5G Network Analysis", layout="wide")

# -----------------------------
# HEADER
# -----------------------------
st.title("📊 Intelligent 5G Network Analysis System")
st.write("Manual input + CSV analysis with anomaly detection and 5G insights")

st.markdown("---")

# =====================================================
# 🧠 MANUAL INPUT SECTION
# =====================================================
st.subheader("🧠 Manual Prediction")

col1, col2 = st.columns(2)

with col1:
    dur = st.number_input("Duration (dur)", 0.0, 1000.0, 1.0)
    sbytes = st.number_input("Sent Bytes (sbytes)", 0, 1000000, 1000)

with col2:
    dbytes = st.number_input("Received Bytes (dbytes)", 0, 1000000, 1000)
    spkts = st.number_input("Sent Packets (spkts)", 0, 10000, 10)
    dpkts = st.number_input("Received Packets (dpkts)", 0, 10000, 10)

if st.button("🔍 Predict Now"):

    features = {
        "dur": dur,
        "sbytes": sbytes,
        "dbytes": dbytes,
        "spkts": spkts,
        "dpkts": dpkts
    }

    result = predict_network(features)

    st.markdown("### 📊 Prediction Result")

    if result.get("status") == "Normal":
        st.success("Normal Traffic")
    elif result.get("status") == "Suspicious":
        st.warning("Suspicious Traffic")
    elif result.get("status") == "Anomaly":
        st.error("🚨 Anomaly Detected")
    else:
        st.info(result.get("status"))

    st.write("Confidence:", result.get("confidence"))

    st.markdown("### 🔍 Network Insights")
    st.write("Traffic:", result.get("traffic"))
    st.write("Quality:", result.get("quality"))
    st.write("Fault:", result.get("fault"))
    st.write("Abnormal:", result.get("abnormal"))

    # -----------------------------
    # 5G INSIGHTS
    # -----------------------------
    st.markdown("### 📶 5G Network Insights")
    st.write("Throughput:", result.get("throughput"))
    st.write("Packet Rate:", result.get("packet_rate"))
    st.write("Uplink Ratio:", result.get("uplink_ratio"))
    st.write("5G Condition:", result.get("5g_condition"))

st.markdown("---")

# =====================================================
# 📁 CSV UPLOAD SECTION
# =====================================================
st.subheader("📁 CSV Upload")

file = st.file_uploader("Upload CSV", type=["csv"])

if file is None:
    st.info("Upload a CSV file to begin")
    st.stop()

df = pd.read_csv(file)

st.write("Data Preview:")
st.dataframe(df.head())

# -----------------------------
# VALIDATION
# -----------------------------
required = ["dur", "sbytes", "dbytes", "spkts", "dpkts"]

for col in required:
    if col not in df.columns:
        st.error(f"Missing column: {col}")
        st.stop()

# -----------------------------
# PROCESSING
# -----------------------------
st.subheader("⚙️ Processing Data...")

progress = st.progress(0)
results = []
total = len(df)

with st.spinner("Running predictions... ⏳"):

    for i, row in df.iterrows():

        features = {
            "dur": row["dur"],
            "sbytes": row["sbytes"],
            "dbytes": row["dbytes"],
            "spkts": row["spkts"],
            "dpkts": row["dpkts"]
        }

        result = predict_network(features)

        results.append({
            "Status": result.get("status"),
            "Confidence": result.get("confidence"),
            "5G Condition": result.get("5g_condition"),
            "Throughput": result.get("throughput"),
            "PacketRate": result.get("packet_rate")
        })

        progress.progress((i + 1) / total)

# -----------------------------
# DISPLAY RESULTS
# -----------------------------
result_df = pd.concat([df, pd.DataFrame(results)], axis=1)

st.success("✅ Processing Complete")

st.subheader("📊 Prediction Results")
st.dataframe(result_df)

# -----------------------------
# SUMMARY
# -----------------------------
st.subheader("📈 Summary")

total = len(result_df)
normal = (result_df["Status"] == "Normal").sum()
suspicious = (result_df["Status"] == "Suspicious").sum()
anomaly = (result_df["Status"] == "Anomaly").sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total", total)
col2.metric("Normal", normal)
col3.metric("Suspicious", suspicious)
col4.metric("Anomaly", anomaly)