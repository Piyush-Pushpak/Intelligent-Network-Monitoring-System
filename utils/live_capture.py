from scapy.all import sniff
import socket

# -----------------------------
# GET LOCAL IP
# -----------------------------
def get_local_ip():
    try:
        return socket.gethostbyname(socket.gethostname())
    except:
        return None

local_ip = get_local_ip()

# -----------------------------
# PROCESS PACKET
# -----------------------------
def process_packet(packet):
    try:
        pkt_info = {}

        # Packet size
        pkt_info["size"] = len(packet)

        # Default
        pkt_info["direction"] = "unknown"

        if packet.haslayer("IP") and local_ip:
            ip = packet["IP"]
            src = ip.src
            dst = ip.dst

            # More robust direction detection
            if src == local_ip:
                pkt_info["direction"] = "sent"
            elif dst == local_ip:
                pkt_info["direction"] = "recv"
            else:
                return None  # Ignore unrelated packets

        return pkt_info

    except:
        return None