def extract_features_from_packets(packets, start_time, end_time):
    try:
        sbytes = 0
        dbytes = 0
        spkts = 0
        dpkts = 0

        for pkt in packets:
            size = pkt.get("size", 0)
            direction = pkt.get("direction", "unknown")

            if direction == "sent":
                sbytes += size
                spkts += 1
            elif direction == "recv":
                dbytes += size
                dpkts += 1

        duration = max(0.001, end_time - start_time)

        # 🚨 Ignore invalid capture
        if spkts + dpkts == 0:
            return None

        return {
            "dur": duration,
            "sbytes": sbytes,
            "dbytes": dbytes,
            "spkts": spkts,
            "dpkts": dpkts
        }

    except:
        return None