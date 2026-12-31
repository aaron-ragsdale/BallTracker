# BallTracker Rev B

Prototype single-axis pan carrier, 82 × 58 mm, 2 layers, through-hole manual assembly. Interchangeable logic development board, discrete passives, socketed 5 V buck-boost regulator and breakout motor driver. Rev B supersedes the 5V-only Rev A carrier for battery use. The motor/encoder are mounted on the mechanical assembly; a six-wire harness connects them to J5.

## Manufacturing

- Open `BallTracker.kicad_pro` in KiCad 10; keep `BallTracker.kicad_sym` and `sym-lib-table` alongside it.
- Upload `BallTracker-rev-b-gerbers.zip` to your PCB fabricator. Suggested 2-layer FR-4, 1.6 mm, 1 oz copper, HASL or lead-free HASL as preferred. Standard plated and non-plated drill files included.
- Hand solder the board; no PCB assembly service needed for this version. Components, sockets, motor, switch, power source and harnesses are separate purchases.
- **Before ordering**: Print `preview/fit.pdf` at actual size (100%, no scaling). Measure 82 × 58 mm, and physically align the ESP32, driver and regulator header holes with the print. Check mounting holes, USB clearance, antenna cutout, connector access, module spacing and enclosure space. The checked-in electrical models do not prove physical fit.
- Four 3.2 mm nonplated mounting holes; use insulating standoffs and keep the enclosure clear of the Wi-Fi antenna. This size prioritizes reusing the larger ESP32 (not the smallest possible phone-mount enclosure).

## Modules

### ESP32

Use the same ELEGOO-style 30-pin ESP-WROOM-32 USB-C board as PassRing/SpeedGates: 2 × 15 headers, 2.54 mm pitch, 25.64 mm row spacing. Component-side installation, antenna toward notch and USB toward bottom. Viewed from the top, J1 (left) starts EN and ends VIN/5V, J2 (right) starts GPIO23 and ends 3V3. GPIO36 (VP), 39 (VN), 34 (battery sense in Rev B) and 35 must be J1 pins 2–5.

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

Motor runs from the switched nominal 6 V battery rail in this revision, not the 5 V ESP32 rail. With AAAs the available motor voltage and torque will vary with battery discharge; with an external regulated 6 V boost the rail can be more consistent. Verify performance under load, especially at peak fresh-cell voltage (up to 6.6 V design target). Test a 100–150 RPM class motor with a printed 3:1 to 4:1 reduction first; adjust the ratio using measured torque/response. If the Pololu 220 RPM motor is used, test more reduction (roughly 5:1–8:1). Use a bearing-supported turntable, secured phone clamp, guarded gears, mechanical end stops and cable strain relief. Use a short motor cable and optionally a 100 nF ceramic capacitor rated >=16 V directly across motor terminals for EMI reduction. Keep encoder leads away from motor leads.

## Power system (Rev B)

```
4 x AAA pack (nominal 6V alkaline), OR
protected 1S LiPo + external regulated 6V boost
          |
external fuse and master switch
          |
       J6 VBAT_IN / GND
          |
          +---- J7 physical motor cutoff ---- VMOTOR ---- TB6612 ---- motor
          |
          +---- J10 5V buck-boost ---- J11 removable 5V link ---- ESP32 VIN
          |                                                        |
          |                                                   ESP32 3.3V
          |                                             encoder / driver logic
          |
          +---- 100k / 47k divider ---- GPIO34 (ADC1, filtered)
```

Nominal input 6.0 V, intended operating/validation range 4.5–6.6 V, external supply target at least 2 A at 6 V for bench tests. No 12 V, USB-PD higher-voltage source, or raw LiPo direct to J6. J6 has no onboard reverse-polarity protection; polarity-check keyed harnesses, install an external appropriately rated fuse near the source and an accessible master switch. Do not rely on the fuse for motor stall protection.

- **4 alkaline AAA:** 6 V nominal; fresh open-circuit voltage can be 6.4 V or slightly higher; operating voltage falls with discharge and load. Expect voltage sag and reduced runtime at high current. Four series cells provide the voltage of four cells, not four times the mAh capacity. Use matched new cells and do not mix chemistries.
- **4 rechargeable NiMH AAA:** 4.8 V nominal (1.2 V each). Buck-boost keeps logic at 5 V over this range; motor will run slower/lower torque than at 6 V. Verify actual current and manufacturer discharge limits.
- **Protected single-cell LiPo:** use a properly rated external fixed 6 V boost converter, a protected cell and matching LiPo charger. For example, if the 6 V output needs 1.5 A peak at 85% efficiency and 3.3 V cell voltage, the cell-side current is about 3.2 A; verify converter and cell discharge ratings, wiring, fuse, temperature and transient capability. Do not assume output-current markings at 5 V apply at 6 V or low cell voltage. The PCB does not charge or protect a raw LiPo, and the regulated 6 V output hides actual cell state of charge. The cell protection and charger are separate. Do not charge an alkaline pack.
- Initial recommendation: current-limited bench supply first; then test AAA and protected LiPo/boost modules with a real phone load and compare voltage droop, runtime, weight and temperature. Measure VM spikes when stopping/reversing, particularly with a boost supply that cannot absorb returned energy. Size the converter, suppression and control strategy based on those measurements.

A simple 5V buck or linear regulator is unsuitable for a four-cell pack that drops near/below 5V under load. The separate buck-boost regulator preserves regulated 5V during typical sag without boosting the motor itself.

### 5 V regulator and isolation

Use [Pololu S9V11F5 #2836](https://www.pololu.com/product/2836) (fixed 5 V; listed $6.95 at design time; 2–16 V operating, 3 V startup; 1.5 A typical continuous rating for input at or above 5V, dependent on thermal/input conditions; approximately 700 mA startup current limit). Size: 7.6 × 11.4 mm. Manufacturer recommends input capacitance near VIN; C4 is 47 µF/16 V. The installed regulator for this revision must be fixed to 5 V, not an adjustable module accidentally set higher.

J10 is a 1×3, 2.54 mm socket. In the PCB top view, pin1 is left, pin2 centre, pin3 right: **VIN (raw nominal 6V), GND, VOUT (5V)**. Fit the module component-side up with its body extending toward the antenna/top of the carrier, and check the physical printed markings match this order before inserting. The [manufacturer's dimension drawing](https://www.pololu.com/file/0J1272/pololu-5v-step-up-step-down-voltage-regulator-s9v11f5-dimensions.pdf) shows the three-hole geometry. Do not reverse VIN and VOUT or substitute a different pinout directly. Other 5 V buck-boost modules may be wired to J10 according to function, provided they have adequate current/voltage and are mechanically secured; pin order is not universal.

J11 is a 1×2 2.54 mm header with a removable rated shunt for the 5 V logic power link. Fit the shunt for battery operation only. **Disconnect J6, open J7 and remove J11 before connecting the ESP32 USB cable for programming.** This prevents USB from backfeeding the regulator output and input. Verify there is no backfeeding with J11 open. Reinstall J11 only after unplugging USB. The regulator module and ESP32 are removable. No onboard charger, battery protection or USB power-path controller.

### Connector pinout

JST-XH means 2.50 mm pitch, keyed vertical BxB-XH-A header with matching housing/crimp contacts. J7 alone is a smaller keyed JST-PH 2.00 mm (2-pin, rated 2 A), physically incompatible with J6.

| Connector | Pin order |
|---|---|
| J5 motor/encoder | 1 GND, 2 ENC_B, 3 ENC_A, 4 3V3, 5 M2 (AO2), 6 M1 (AO1) |
| J6 nominal 6V input (XH) | 1 VBAT_IN, 2 GND |
| J7 motor power cutoff (PH) | 1 VBAT_IN, 2 VMOTOR (connect through rated external SPST switch) |
| J8 two NC limit switches | 1 GND common, 2 LEFT, 3 RIGHT |
| J9 optional angle sensor/I2C | 1 GND, 2 3V3, 3 SDA, 4 SCL |
| J10 regulator socket | 1 VIN, 2 GND, 3 VOUT (5V) |
| J11 5V logic link | 1 5V_REG, 2 5V to ESP32 VIN; install shunt in battery mode |

J5 pin order matches the Pololu reference motor's signal order, **not its connector size**. Build a keyed XH-to-motor pigtail; verify wiring by function, never by assuming wire colors. The quadrature output voltage must never exceed 3.3 V. Power the encoder from pin 4, not the motor rail. A/B have separate 10 kΩ pull-ups.

J7 is switched **positive** motor supply, not a power input or ground connector; use a >=2 A DC rated switch reachable at all times. Leave open during programming and continuity checks. Use J6 only for input power, never J7. Both J8 inputs have pullups; wire each normally-closed switch to GND. Open/high means stop/fault. For unloaded bench checks only, shunts may substitute for the switches, but remove them before mounting the phone. J9 can attach a 3.3 V compatible absolute angle sensor (e.g. an AS5600 breakout with 3.3 V pullups), not required for Rev B.

C1 sits on the switched motor rail, C2 on ESP32 5V, C3 on 3.3V, C4 at the regulator input. Observe capacitor polarity. C5 filters the optional rail sense; R6/R7 are 1% 100k/47k. 0.8 mm nominal power tracks and two ground pours; all modules/passives are hand-solderable.

### Supply-voltage sensing

GPIO34 / ADC1 monitors the **input rail**, not the LiPo cell behind a boost converter. The divider is 100k (top) and 47k (bottom), ratio 47/147. At 6.6 V, the ADC sees about 2.11 V. Reconstruct input voltage as calibrated ADC voltage × 147/47. Use the correct ADC attenuation, calibration, settle time and filtered measurements; validate against a multimeter across the expected range. The initial firmware design should stop motor motion below approximately 4.5 V (tune cutoff/hysteresis with the chosen cell chemistry and measured sag). No hardware low-voltage cutoff or state-of-charge estimation is implemented; protected LiPo must retain independent cell-side undervoltage protection.

## Bench sequence

1. Print and physically fit both modules before ordering. Confirm driver header order by labels on its underside (J3/J4 above); test-fit with USB cable and power switch.
2. Unpowered, without modules, check continuity against `pinmap.csv`; confirm VBAT_IN/5V_REG/5V/3V3/GND are not shorted, J7 open isolates VM from VBAT_IN, J11 removed isolates 5V_REG from ESP32 5V, and motor outputs do not short ground or power. Inspect solder bridges and capacitor polarity.
3. Install J10 regulator only, J11 shunt removed. With motor cutoff open and ESP32 removed, apply current-limited nominal 6 V; verify 5 V at J10 VOUT and no voltage at J1 pin 15. Power off, install ESP32 and J11 shunt, then power on and measure 5 V, 3.3 V, STBY low at reset and calibrated input ADC. Repeat with 4.5–6.6 V bench input and load transients. Verify startup and USB isolation before programming.
4. Install driver with motor disconnected, measure rail polarity and STBY; verify both NC limits read LOW normally and HIGH on actuation/disconnection. Check encoder A/B swing 0–3.3 V and tick sequence with motor unpowered. Test power cutoff.
5. Guard and hold the motor securely, no phone. Use a bench supply and conservative current limit; start at low PWM with very short jog tests. Check motor current, supply dips/spikes, ESP32 resets and driver temperature. Confirm hardware cutoff removes motor torque, firmware stops on open limits/link loss/stall/encoder fault, and no unexpected motion at boot.
6. Only after unloaded checks, add phone mass on a supported turntable and test mechanical strength, backlash, stopping distance, speed, overshoot, battery duration, thermal behavior, tip stability and strain relief. Enclose the moving drive; prevent access to pinch points. Do not deploy around children before validation.

## Checks

KiCad 10.0.8 ERC: 0 errors/0 warnings. PCB DRC: 0 violations, 0 unconnected items and 0 schematic parity issues. Reports are checked in. The independent `verify_power.py` check of the actual PCB netlist also confirms the battery, motor, 5V regulator output, ESP32 rail, and ADC nets are distinct and correctly assigned; see `power-check.txt`. The schematic uses passive interface symbols rather than full vendor electronics; ERC is a connectivity check, not electrical simulation of the modules. No hardware has been physically tested. Firmware and mechanical enclosure remain to be implemented.
