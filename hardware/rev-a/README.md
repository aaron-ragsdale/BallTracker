# BallTracker Rev A

Prototype single-axis pan carrier, 72 × 58 mm, 2 layers, through-hole manual assembly. Interchangeable logic development board, discrete passives and breakout motor driver. The motor/encoder are mounted on the mechanical assembly; a six-wire harness connects them to J5.

## Manufacturing

- Open `BallTracker.kicad_pro` in KiCad 10; keep `BallTracker.kicad_sym` and `sym-lib-table` alongside it.
- Upload `BallTracker-rev-a-gerbers.zip` to your PCB fabricator. Suggested 2-layer FR-4, 1.6 mm, 1 oz copper, HASL or lead-free HASL as preferred. Standard plated and non-plated drill files included.
- Hand solder the board; no PCB assembly service needed for this version. Components, sockets, motor, switch, power source and harnesses are separate purchases.
- **Before ordering**: Print `preview/fit.pdf` at actual size (100%, no scaling). Measure 72 × 58 mm, and physically align the ESP32 and driver header holes with the print. Check mounting holes, USB clearance, antenna cutout, connector access and enclosure space. The checked-in electrical models do not prove physical fit.
- Four 3.2 mm nonplated mounting holes; use insulating standoffs and keep the enclosure clear of the Wi-Fi antenna. This size prioritizes reusing the larger ESP32 (not the smallest possible phone-mount enclosure).

## Modules

### ESP32

Use the same ELEGOO-style 30-pin ESP-WROOM-32 USB-C board as PassRing/SpeedGates: 2 × 15 headers, 2.54 mm pitch, 25.64 mm row spacing. Component-side installation, antenna toward notch and USB toward bottom. Viewed from the top, J1 (left) starts EN and ends VIN/5V, J2 (right) starts GPIO23 and ends 3V3. GPIO36 (VP), 39 (VN), 34 and 35 must be J1 pins 2–5.

**Not** the 38-pin ESP32 DevKit, the 44-pin ESP32-S3 from ShotTracker or a XIAO board. Swapping board families requires a different adapter.

### TB6612FNG breakout

Use a SparkFun-style 2 × 8 breakout with nominal 0.6 in (15.24 mm) row spacing and 2.54 mm pitch. Component side up, VM/PWMA toward the same end as the ESP32 antenna. The actual carrier layout is:

| Row J3 (left, top to bottom) | Row J4 (right, top to bottom) |
|---|---|
| VM | PWMA |
| VCC | AIN2 |
| GND | AIN1 |
| AO1 | STBY |
| AO2 | BIN1 |
| BO2 | BIN2 |
| BO1 | PWMB |
| GND | GND |

Use only channel A; channel B inputs grounded, outputs open. Logic power is 3.3 V. The 10 kΩ STBY pulldown keeps the driver off while the ESP32 resets. The recommended candidate is the [Maker's Pet TB6612FNG breakout](https://makerspet.com/product/tb6612fng-motor-driver-breakout-board/) (listed $3.50–4.50; specified spacing 15.36 mm ≈ 0.6 in; back photo confirms pin order). Verify the 0.12 mm spacing difference fits real sockets before fab; do not substitute a module with another pin layout. [SparkFun's electrical documentation](https://learn.sparkfun.com/tutorials/tb6612fng-hookup-guide) is an additional electrical reference. The motor driver chip rating is not the same as a validated enclosed-board continuous current rating.

### DC motor + encoder

Reference motor: [Pololu 5138, 100:1 MP 6V 12-CPR quadrature](https://www.pololu.com/product/5138): 10 × 12 mm gearbox cross section; 220 RPM no-load at 6 V; theoretical stall 0.67 A at 6 V; encoder VCC 2.7–18 V. Power encoder at 3.3 V. It has a 6-pin JST-SH-style cable connector; cable sold separately. This documented motor costs about $30; it is a reference electrical envelope rather than the cheapest option.

A budget candidate is [Aslong JGA12-N20B-6-100](https://www.robotshop.com/products/aslong-motor-dc-6v-100rpm-3mm-shaft-mini-metal-gearwheel-gear-motor-n20-w-encoder-cable) at $8.85 at time of design. The listing does not establish stall current, and its gear-ratio description is inconsistent. Do not approve this motor for the board without manufacturer confirmation of <=0.8 A stall at 6 V, 3.3 V encoder operation/output, wire order, and measured speed. Equivalent small 6 V N20 motors with two independent quadrature channels are fine if those conditions hold. Do not buy high-power 6V or 12V variants blindly.

Motor runs from regulated 5 V in this rev, not 6 V or 12 V. Expect less speed and torque than the 6 V ratings, and verify performance under load. Test a 100–150 RPM class motor with a printed 3:1 to 4:1 reduction first; adjust the ratio using measured torque/response. If the Pololu 220 RPM motor is used, test more reduction (roughly 5:1–8:1). Use a bearing-supported turntable, secured phone clamp, guarded gears, mechanical end stops and cable strain relief. Use a short motor cable and optionally a 100 nF ceramic capacitor rated >=16 V directly across motor terminals for EMI reduction. Keep encoder leads away from motor leads.

## Power and wiring

JST-XH means 2.50 mm pitch, keyed vertical BxB-XH-A header with matching housing/crimp contacts. J7 alone is a smaller keyed JST-PH 2.00 mm (2-pin, rated 2 A) so the motor switch cannot be accidentally plugged into the 5 V inlet.

| Connector | Pin order |
|---|---|
| J5 motor/encoder | 1 GND, 2 ENC_B, 3 ENC_A, 4 3V3, 5 M2 (AO2), 6 M1 (AO1) |
| J6 5V regulated input | 1 +5V, 2 GND |
| J7 motor power cutoff | 1 +5V, 2 VMOTOR (connect through rated external SPST switch) |
| J8 two NC limit switches | 1 GND common, 2 LEFT, 3 RIGHT |
| J9 optional angle sensor/I2C | 1 GND, 2 3V3, 3 SDA, 4 SCL |

J5 pin order matches the Pololu reference motor's signal order, **not its connector size**. Build a keyed XH-to-motor pigtail; verify wiring by function, never by assuming wire colors. The quadrature output voltage must never exceed 3.3 V. Power the encoder from pin 4, not the motor rail. A/B have separate 10 kΩ pull-ups.

Power J6 with a protected regulated 5 V supply rated at least 2 A (e.g. a USB power bank with suitable 5 V lead); install an external inline fuse suitable for the wiring and supply (initial target 1.5 A). Do not use an unregulated cell, 6 V, 12 V, or a USB-PD trigger at any higher voltage. The external fuse is not motor stall protection. J7 is switched **positive** motor supply, not a power input or ground connector; use a >=2 A DC rated switch reachable at all times. Leave open during programming and continuity checks. A grounded two-pin power harness must not be plugged into J7. J6 is XH2.50; J7 is PH2.00. Label and secure the harnesses distinctly. No onboard charger, boost converter or USB power-path isolation. **Disconnect J6 before plugging an ESP32 USB cable; never power motor from the programming USB port.** Use local wireless diagnostics when powered by J6. Power bank shutdown behavior and regeneration/rail transients must be measured.

Both J8 inputs have pullups; wire each normally-closed switch to GND. Open/high means stop/fault. For unloaded bench checks only, shunts may substitute for the switches, but remove them before mounting the phone. J9 can attach a 3.3 V compatible absolute angle sensor (e.g. an AS5600 breakout with 3.3 V pullups), not required for Rev A. Incremental encoder alone cannot measure absolute startup angle.

Through-hole capacitor C1 sits on the switched motor supply; C2 on the logic 5 V rail; C3 on 3.3 V. Observe polarity. 0.8 mm motor and 5 V tracks, two ground pours, removable modules, 5 × 10 kΩ resistors.

## Bench sequence

1. Print and physically fit both modules before ordering. Confirm driver header order by labels on its underside (J3/J4 above); test-fit with USB cable and power switch.
2. Unpowered, without modules, check continuity against `pinmap.csv`; confirm 5V/3V3/GND are not shorted, J7 open isolates VM from 5V, and motor outputs do not short ground or power. Inspect solder bridges and capacitor polarity.
3. Install the ESP32 only; use a current-limited regulated 5 V supply. J7 open, motor unplugged; measure 5 V, 3.3 V and STBY low at reset.
4. Install driver with motor disconnected, measure rail polarity and STBY; verify both NC limits read LOW normally and HIGH on actuation/disconnection. Check encoder A/B swing 0–3.3 V and tick sequence with motor unpowered. Test power cutoff.
5. Guard and hold the motor securely, no phone. Use a bench supply and conservative current limit; start at low PWM with very short jog tests. Check motor current, supply dips/spikes, ESP32 resets and driver temperature. Confirm hardware cutoff removes motor torque, firmware stops on open limits/link loss/stall/encoder fault, and no unexpected motion at boot.
6. Only after unloaded checks, add phone mass on a supported turntable and test mechanical strength, backlash, stopping distance, speed, overshoot, battery duration, thermal behavior, tip stability and strain relief. Enclose the moving drive; prevent access to pinch points. Do not deploy around children before validation.

## Checks

KiCad 10.0.8 ERC: 0 errors/0 warnings. PCB DRC: 0 violations, 0 unconnected items and 0 schematic parity issues. Reports are checked in. The schematic uses passive interface symbols rather than full vendor electronics; ERC is a connectivity check, not electrical simulation of the modules. No hardware has been physically tested. Firmware and mechanical enclosure remain to be implemented.
