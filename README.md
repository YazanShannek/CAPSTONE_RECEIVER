# CAPSTONE_RECEIVER
Four-device sensor receiver and model-independent experimental data export. Python 3.9+; standard library only.

## Run
1. Download/clone this repo and open in VS Code. Keep the original FoG-STAR sensor_data.csv unchanged and local.
2. Flash the four updated sketches from https://github.com/YazanShannek/fog-wearable-arduino after verifying each device's wiring and safety. Put laptop IPv4, Wi-Fi credentials and sample rate in each local secrets.h.
3. On a trusted local Wi-Fi network, allow incoming UDP 5005 for the receiver if needed. Do not disable the firewall.
4. Run `python receiver.py --rate 1` for the initial one-reading-per-second bench test. Test each device then all four. Check ONLINE, packet counters, rate mismatch, and combined frame count.
5. Later, set all four firmware configurations to 50 Hz and reflash, then run `python receiver.py --rate 50 --window-seconds 3`. Verify actual timing before model use.
6. Stop with Ctrl+C.

## Outputs (created automatically)
- data/live_sensor_data.csv: raw validated packets, original schema preserved. Old firmware or mismatched-rate packets are kept here only.
- data/combined_sensor_data.csv: 24 features per approximate arrival-time group, with session ID, rate, sequence numbers and timing metadata.
- data/ai_window.json: latest experimental window and status. A complete window contains feature_order and model_input of shape (rate * window_seconds, 24); no model-specific normalization or labels.
- All data files stay local and are ignored by Git.

## Model interface
Order is LEFT_LEG, RIGHT_LEG, HAND, LOWER_BACK, each with acc_x, acc_y, acc_z, gyro_x, gyro_y, gyro_z. Units m/s² and rad/s.
Use the exported window only if status is complete_bench_window, all devices are online, generated_at is fresh, and the rate matches the planned experiment. The file is invalidated on graceful shutdown; a forced termination can leave an old file, so always check timestamp and session.
The builder pairs packets by laptop monotonic reception times, not synchronized sensor clocks. It rejects excessive arrival spread and clears the window on detected sequence gaps, possible restarts and stale groups. No missing values are invented. Nominal default tolerance is one sample interval (1000 ms at 1 Hz, 20 ms at 50 Hz). This is not evidence of actual measurement synchronization. Real-time clock alignment, sensor orientation/units, verified sampling, and model-specific preprocessing are still required.
The 1 Hz mode is ONLY for connection tests. Even 50 Hz must be validated against the dataset and model before any FoG prediction. No external API calls or patient warnings are implemented; do not send identifiable or patient data without appropriate authorization.

## Checks
Run `python -m unittest discover -v` for synthetic grouping tests. These do not validate network or clinical performance.

References:
- https://docs.python.org/3/library/socket.html
- https://docs.python.org/3/library/csv.html
