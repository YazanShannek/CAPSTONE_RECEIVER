import csv
import json
import math
import socket
import time
from datetime import datetime, timezone
from config import UDP_IP, UDP_PORT, BUFFER_SIZE, DEVICE_IDS, CSV_FILE, CSV_COLUMNS

SENSOR_FIELDS = ("acc_x", "acc_y", "acc_z", "gyro_x", "gyro_y", "gyro_z")


def valid_packet(data):
    if not isinstance(data, dict) or data.get("device_id") not in DEVICE_IDS:
        return False
    for key in ("timestamp_ms", "sequence"):
        value = data.get(key)
        if type(value) is not int or value < 0:
            return False
    for key in SENSOR_FIELDS:
        value = data.get(key)
        if type(value) not in (int, float) or not math.isfinite(value):
            return False
    return True


def main():
    CSV_FILE.parent.mkdir(parents=True, exist_ok=True)
    packet_counts = dict.fromkeys(DEVICE_IDS, 0)
    latest = {}
    invalid = 0
    last_display = time.monotonic()
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.bind((UDP_IP, UDP_PORT))
            sock.settimeout(0.5)
            with CSV_FILE.open("a+", newline="", encoding="utf-8") as file:
                file.seek(0)
                first_row = next(csv.reader(file), None)
                if first_row is not None and first_row != CSV_COLUMNS:
                    raise ValueError("Existing CSV has incompatible columns; preserve it and choose a new output file.")
                file.seek(0, 2)
                writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
                if file.tell() == 0:
                    writer.writeheader()
                    file.flush()

                print("=" * 45)
                print("CAPSTONE SENSOR RECEIVER")
                print(f"Listening on UDP port {UDP_PORT}")
                print("Waiting for ESP32 devices...")
                print(f"Saving data to: {CSV_FILE}")
                print("=" * 45, flush=True)

                while True:
                    try:
                        packet, address = sock.recvfrom(BUFFER_SIZE)
                        received_at = datetime.now(timezone.utc).isoformat()
                    except socket.timeout:
                        packet = None

                    if packet is not None:
                        try:
                            data = json.loads(packet.decode("utf-8"))
                            if not valid_packet(data):
                                raise ValueError("Invalid packet")
                        except (ValueError, TypeError, OverflowError, RecursionError):
                            invalid += 1
                        else:
                            data["received_at"] = received_at
                            writer.writerow({key: data[key] for key in CSV_COLUMNS})
                            device_id = data["device_id"]
                            packet_counts[device_id] += 1
                            latest[device_id] = data

                    now = time.monotonic()
                    if now - last_display >= 1.0:
                        file.flush()
                        if latest:
                            for device_id, data in latest.items():
                                acc = ", ".join(f"{data[k]:.3f}" for k in SENSOR_FIELDS[:3])
                                gyro = ", ".join(f"{data[k]:.3f}" for k in SENSOR_FIELDS[3:])
                                print(f"{device_id} | ACC: {acc} | GYRO: {gyro}")
                            print(f"Total packets: {packet_counts} | Invalid: {invalid}", flush=True)
                            latest.clear()
                        last_display = now

    except KeyboardInterrupt:
        print("\nReceiver stopped.")
    except (OSError, ValueError) as exc:
        print(f"Receiver error: {exc}")
        raise SystemExit(1) from exc
    finally:
        print(f"Total packets: {packet_counts} | Invalid: {invalid}")
        print(f"CSV: {CSV_FILE}")


if __name__ == "__main__":
    main()
