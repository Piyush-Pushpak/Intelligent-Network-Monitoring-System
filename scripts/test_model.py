import sys
import os

# Fix import path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.predictor import predict_network

# -----------------------------
# TEST SAMPLES
# -----------------------------
samples = [
    {
        "dur": 1.2,
        "sbytes": 5000,
        "dbytes": 3000,
        "spkts": 50,
        "dpkts": 40
    },
    {
        "dur": 0.5,
        "sbytes": 200000,
        "dbytes": 1000,
        "spkts": 300,
        "dpkts": 10
    },
    {
        "dur": 2.0,
        "sbytes": 1000,
        "dbytes": 1000,
        "spkts": 10,
        "dpkts": 10
    }
]

# -----------------------------
# RUN TEST
# -----------------------------
print("\n🔍 Testing Model...\n")

for i, sample in enumerate(samples):
    result = predict_network(sample)

    print(f"\nSample {i+1}")
    print("----------------------------")
    print("Status:", result["status"])
    print("Confidence:", result["confidence"])
    print("Reason:", result["reason"])
    print("Traffic Condition:", result["traffic"])
    print("Connectivity Quality:", result["quality"])
    print("Fault Detection:", result["fault"])
    print("Abnormal Behavior:", result["abnormal"])