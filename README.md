# CAPSTONE_RECEIVER

Python receiver for the wearable AI-based Freezing of Gait prediction capstone prototype.

## Requirements
- Python 3.9 or later and VS Code.
- No third-party Python packages are needed.
- ESP32-S3 firmware: https://github.com/YazanShannek/fog-wearable-arduino

## Run
1. Download or clone this repository and open its folder in VS Code.
2. Connect the laptop and ESP32 devices to the same Wi-Fi network.
3. Run `ipconfig` on Windows and verify the Wi-Fi IPv4 address. Set that address in each Arduino sketch's `laptopIP`. Keep the Python listening address at `0.0.0.0`.
4. Open the VS Code terminal and run `python receiver.py` (or `py receiver.py` on Windows).
5. If prompted, allow the receiver through the firewall on the trusted private network only. UDP port 5005 must be reachable locally.
6. Start the programmed devices on the bench, first individually and then together. Stop the receiver with Ctrl+C.

## Data
The program automatically creates `data/live_sensor_data.csv` with a header and appends validated samples. Do not overwrite the original FoG-STAR dataset (`sensor_data.csv`). Both CSV files are excluded from Git.

Expected device IDs: LEFT_LEG, RIGHT_LEG, HAND, LOWER_BACK.
UDP JSON fields: device_id, timestamp_ms, sequence, acc_x, acc_y, acc_z, gyro_x, gyro_y, gyro_z. A laptop UTC reception timestamp is added to every saved row.

Nominal rate: 50 Hz per device, 200 packets per second total if all four devices transmit successfully. Acceleration is in m/s²; gyroscope readings are in rad/s.

## Limitations
This is the initial collection stage, not a synchronized AI input pipeline. Device timestamps are independent uptime clocks. UDP may lose, reorder or duplicate packets. The receiver validates packet fields and counts received packets but does not yet calculate packet loss or synchronize devices. Actual rate and unit compatibility with FoG-STAR need verification. The software has not been verified on the physical devices. Bench prototype only; no patient testing without appropriate approvals.

## References
- Python sockets: https://docs.python.org/3/library/socket.html
- Python CSV: https://docs.python.org/3/library/csv.html
- Microsoft ipconfig: https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/ipconfig
