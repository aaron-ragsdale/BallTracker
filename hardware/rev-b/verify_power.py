#!/usr/bin/env python3
"""Check Rev B power rail topology from the actual PCB, not the intended schematic."""
from pathlib import Path
import pcbnew as p
board=p.LoadBoard(str(Path(__file__).resolve().parent/'BallTracker.kicad_pcb'))
pads={(f.GetReference(),pad.GetNumber()):pad.GetNetname().strip('/')
      for f in board.GetFootprints() for pad in f.Pads() if pad.GetNumber()}
expected={
 'VBAT_IN':{('J6','1'),('J7','1'),('J10','1'),('C4','1'),('R6','1')},
 'VMOTOR':{('J7','2'),('J3','1'),('C1','1')},
 '+5V_REG':{('J10','3'),('J11','1')},
 '+5V':{('J11','2'),('J1','15'),('C2','1')},
 'VBAT_SENSE':{('R6','2'),('R7','1'),('C5','1'),('J1','4')},
}
for rail,required in expected.items():
    actual={key for key,val in pads.items() if val==rail}
    assert actual==required,(rail,actual,required)
    print(f'{rail}: {", ".join("-".join(key) for key in sorted(actual))} [PASS]')
for key in [('J6','2'),('J10','2'),('C4','2'),('C5','2'),('R7','2')]:
    assert pads[key]=='GND',(key,pads[key])
assert pads[('J2','15')]=='+3V3'
assert pads[('J3','2')]=='+3V3'
assert pads[('J5','4')]=='+3V3'
print('All expected ground returns and 3.3V logic connections [PASS]')
print('Power rails are distinct in PCB netlist; regulator and jumpers bridge them only externally.')
print('Hardware voltage, current, isolation under USB, and dynamic load behavior still require physical testing.')
