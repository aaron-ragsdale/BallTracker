# Motor-control interface (Rev A/B)

This is the design contract for subsequent firmware development, not a completed motor-control implementation.

| Function | ESP32 GPIO |
|---|---:|
| TB6612 PWMA | 25 |
| TB6612 AIN1 | 26 |
| TB6612 AIN2 | 27 |
| TB6612 STBY | 23 |
| Encoder A | 32 |
| Encoder B | 33 |
| NC left limit | 18 |
| NC right limit | 19 |
| Optional I2C SDA | 21 |
| Optional I2C SCL | 22 |
| Input-rail sense (Rev B only) | 34 |

Both limits read LOW with normally-closed switches healthy, HIGH on limit/open wire. STBY has a hardware 10 kΩ pulldown; leave it LOW and PWM zero until initialization and explicit user arming. A motor-side physical cutoff switch interrupts VM independently.

For Rev B, GPIO34 is ADC1 and sees the input rail through a 100k/47k divider and a 100nF filter. Reconstruct voltage using calibrated ADC reading × 147/47. Test a motor-disable threshold near 4.5V with hysteresis, filtered measurements and the selected chemistry. This input monitors the *6V boost output* for a LiPo source, not cell voltage; independent cell protection is mandatory. Leave ADC sensing disabled for Rev A. J11 must be removed, J7 open and source disconnected before USB programming on Rev B.

## Initial software progression

1. With motor power physically off, log encoder ticks and limit-input states. Check counts in both directions and measure actual counts per turn by rotating the output axis (with motor unpowered and without forcing a non-backdrivable gearbox).
2. With motor unloaded or guarded and current-limited supply, exercise short bounded low-duty jogs in each direction. Never energize the motor merely because a client connects. Test cutoff, limit switches, and stall/no-encoder-motion response.
3. Add a locally scheduled encoder speed/position loop, rate-limited acceleration/deceleration, and explicit homing or an output-axis angle sensor. Incremental encoders do not establish absolute angle at boot. A motor-side encoder cannot measure all external gearbox backlash.
4. Add Wi-Fi control. Run phone and laptop on the same local network as the ESP32, or use a dedicated router/ESP32 AP if video topology permits. Send newest-only timestamped commands and status; use a monotonically increasing sequence counter, short lease (initial 250 ms), and reject stale commands. The ESP32 must stop and disarm on lost command stream, open limit, encoder fault/stall, or reset; cap speed/acceleration and angle in firmware and do not remotely override the physical switch. A lease must be enforced independently of any potentially blocking network handler.
5. Use a deadband around the image center and filtered ball position, e.g. normalized error = (ball_x - image_center_x) / (image_width/2). Convert error into bounded angular velocity. Low confidence or lost detection means stop, not blindly sweep. Start with a local pan range constrained by mechanical end stops and measured stopping distance. Do not automatically command large movements after reacquisition.
6. Compare Wi-Fi and BLE transport using end-to-end camera-to-pan latency, jitter, missed/delayed commands, tracking error and phone stability. Control at 10–20 Hz initially, local motor/encoder loop at a faster deterministic rate. Tune based on actual mechanism and measured latency.

A true closed-loop controller and vision/streaming stack have not been implemented or tested in this revision.
