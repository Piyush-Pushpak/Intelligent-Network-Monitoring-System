import sys
import os

# Fix import path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
import time
from datetime import datetime
from collections import deque
from scapy.all import sniff

from utils.live_capture import process_packet
from utils.feature_extractor import extract_features_from_packets
from utils.predictor import predict_network

# -----------------------------
# CONFIG
# -----------------------------
st.set_page_config(
    page_title="5G Network Monitoring",
    layout="wide"
)

# -----------------------------
# CREATE LOG FOLDER
# -----------------------------
os.makedirs("logs", exist_ok=True)

# -----------------------------
# SESSION STATE
# -----------------------------
if "running" not in st.session_state:
    st.session_state.running = False

if "log_buffer" not in st.session_state:
    st.session_state.log_buffer = deque(maxlen=100)

if "recent_preds" not in st.session_state:
    st.session_state.recent_preds = []

# -----------------------------
# HEADER
# -----------------------------
st.title("📡 Intelligent 5G Network Monitoring System")

st.caption("Running on Private 5G Network Environment")

st.markdown("""
This system performs:
- Real-time network traffic monitoring
- ML-based anomaly detection
- 5G performance evaluation
""")

st.markdown("---")

# -----------------------------
# CONTROL BUTTONS
# -----------------------------
col1, col2 = st.columns(2)

if col1.button("▶️ Start Monitoring"):
    st.session_state.running = True

if col2.button("⏹ Stop Monitoring"):
    st.session_state.running = False
    st.session_state.recent_preds = []

st.markdown("---")

# -----------------------------
# LIVE CAPTURE
# -----------------------------
if st.session_state.running:

    packets = []
    start_time = time.time()

    def handle(packet):
        pkt = process_packet(packet)

        if pkt:
            packets.append(pkt)

    # Capture packets for 3 seconds
    sniff(prn=handle, timeout=3, store=False)

    end_time = time.time()

    # Extract features
    features = extract_features_from_packets(
        packets,
        start_time,
        end_time
    )

    if features:

        # Predict
        result = predict_network(features)

        # -----------------------------
        # SMOOTHING
        # -----------------------------
        st.session_state.recent_preds.append(result["status"])

        if len(st.session_state.recent_preds) > 5:
            st.session_state.recent_preds.pop(0)

        final_status = max(
            set(st.session_state.recent_preds),
            key=st.session_state.recent_preds.count
        )

        result["status"] = final_status

        # -----------------------------
        # CREATE LOG ENTRY
        # -----------------------------
        log_entry = {
            "Time": datetime.now().strftime("%H:%M:%S"),

            "Upload": features["sbytes"],
            "Download": features["dbytes"],
            "Packets": features["spkts"] + features["dpkts"],

            "Status": result.get("status"),
            "Confidence": result.get("confidence"),

            # Network Insights
            "Traffic": result.get("traffic"),
            "Quality": result.get("quality"),
            "Fault": result.get("fault"),
            "Abnormal": result.get("abnormal"),

            # 5G Insights
            "Throughput": result.get("throughput"),
            "PacketRate": result.get("packet_rate"),
            "UplinkRatio": result.get("uplink_ratio"),
            "5GCondition": result.get("5g_condition")
        }

        # Store in memory
        st.session_state.log_buffer.appendleft(log_entry)

        # -----------------------------
        # SAVE TO CSV
        # -----------------------------
        df_save = pd.DataFrame(list(st.session_state.log_buffer))

        df_save.to_csv(
            "logs/live_5g_results.csv",
            index=False
        )

# -----------------------------
# DISPLAY LIVE STATUS
# -----------------------------
st.subheader("📊 Live Status")

if len(st.session_state.log_buffer) > 0:

    latest = st.session_state.log_buffer[0]

    # Metrics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Upload (Bytes)",
        latest["Upload"]
    )

    col2.metric(
        "Download (Bytes)",
        latest["Download"]
    )

    col3.metric(
        "Packets",
        latest["Packets"]
    )

    # -----------------------------
    # STATUS DISPLAY
    # -----------------------------
    if latest["Status"] == "Normal":
        st.success("✅ Normal Traffic")

    elif latest["Status"] == "Suspicious":
        st.warning("⚠️ Suspicious Traffic")

    elif latest["Status"] == "Anomaly":
        st.error("🚨 Anomaly Detected")

    elif latest["Status"] == "No Traffic":
        st.info("No active traffic detected")

    else:
        st.info(latest["Status"])

    st.write("Confidence:", latest.get("Confidence"))

    # -----------------------------
    # NETWORK INSIGHTS
    # -----------------------------
    st.markdown("### 🔍 Network Insights")

    st.write("Traffic Condition:", latest.get("Traffic"))

    st.write(
        "Connectivity Quality:",
        latest.get("Quality")
    )

    st.write(
        "Fault Detection:",
        latest.get("Fault")
    )

    st.write(
        "Abnormal Behavior:",
        latest.get("Abnormal")
    )

    # -----------------------------
    # 5G INSIGHTS
    # -----------------------------
    st.markdown("### 📶 5G Network Insights")

    st.write(
        "Throughput:",
        latest.get("Throughput")
    )

    st.write(
        "Packet Rate:",
        latest.get("PacketRate")
    )

    st.write(
        "Uplink Ratio:",
        latest.get("UplinkRatio")
    )

    st.write(
        "5G Condition:",
        latest.get("5GCondition")
    )

else:
    st.info("Click 'Start Monitoring' to begin")

st.markdown("---")

# -----------------------------
# REAL-TIME GRAPHS
# -----------------------------
st.subheader("📈 Real-Time Traffic Graphs")

if len(st.session_state.log_buffer) > 1:

    graph_df = pd.DataFrame(
        list(st.session_state.log_buffer)
    )

    # Reverse order for graph
    graph_df = graph_df.iloc[::-1]

    st.markdown("### Upload / Download")

    st.line_chart(
        graph_df[["Upload", "Download"]]
    )

    st.markdown("### Throughput")

    st.line_chart(
        graph_df[["Throughput"]]
    )

# -----------------------------
# ACTIVITY LOG
# -----------------------------
st.subheader("📜 Activity Log")

if len(st.session_state.log_buffer) > 0:

    df = pd.DataFrame(
        list(st.session_state.log_buffer)
    )

    st.dataframe(df)

    # -----------------------------
    # DOWNLOAD BUTTON
    # -----------------------------
    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇ Download Results",
        data=csv,
        file_name="5g_network_results.csv",
        mime="text/csv"
    )

else:
    st.write("No data yet...")

# -----------------------------
# AUTO REFRESH
# -----------------------------
if st.session_state.running:
    time.sleep(2)
    st.rerun()