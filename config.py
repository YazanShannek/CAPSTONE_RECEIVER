from pathlib import Path

# UDP network settings (listen on all local interfaces).
UDP_IP = "0.0.0.0"
UDP_PORT = 5005
BUFFER_SIZE = 4096

DEVICE_IDS = ["LEFT_LEG", "RIGHT_LEG", "HAND", "LOWER_BACK"]
SAMPLE_RATE = 50  # Nominal rate; verify during hardware testing.

# Keep live recordings separate from the original FoG-STAR dataset.
CSV_FILE = Path(__file__).resolve().parent / "data" / "live_sensor_data.csv"
CSV_COLUMNS = [
    "received_at", "device_id", "timestamp_ms", "sequence",
    "acc_x", "acc_y", "acc_z", "gyro_x", "gyro_y", "gyro_z"
]
