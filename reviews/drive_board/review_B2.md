# Independent re-review of knee_drive rev B2 (review15)

Desk review: files, my own scripts (review15/scripts), data sheets and distributor records. **Nothing was built, measured, ordered or sent to a vendor.** kicad/, r15/ and out/ were not changed. fix15.md was read last. The reviewed board (md5 ca4bac4d...) equals kicad/knee_drive_routed.kicad_pcb.

## Verdict

**May be ordered as a bench prototype only after the listed fixes.** No copper change is strictly required. Scope: current-limited supply, no battery, not on a robot.

### Before order
1. Written fab answer: 0.45/0.20 mm vias (0.125 mm ring) accepted on 2 oz outer copper, and the 8-layer 2 oz / 1 oz build confirmed. The build name JLC081621-7628 is quoted by the designer; the copy of the fab's calculator page I got did not show it.
2. Gate resistors: R52 and R53 are on the parts list as 0 ohm. Change them to 3.3 ohm (order 4.7 ohm as spares, with part numbers).
3. Correct the firmware table in drive_board_notes.md: it still allows 600/1200 mA before first switching, while section 8 says 50-150 mA. The first setting is unsafe on phase A (see Gate drive).
4. Check placement rotations against the assembler's preview, U1, U3-U7, D1-D8 and Q1-Q6 first.

Recommended in the same edit, not blocking: N1 below.

### At the bench, in this order
1. No bus power: check shorts, then +5 V, +3V3 from a separate supply through the R22 link position.
2. Bus at 12-15 V, then 24 V, supply limit about 0.5-1 A, motor not connected. Write and read back the driver registers before any PWM.
3. **First measurement: phase A gate and phase waveforms** (list under Gate drive).
4. 62 V trip: slow ramp for the threshold, then the delay with a step.
5. Current offset and polarity, STOP wire, over-current trip, buck switch node and 5 V ripple (N1).
6. Encoder angle against bus current (F17).
7. No live plugging. Conformal coating before running at full bus voltage.

## F1-F17

| # | Status | My evidence |
|---|---|---|
| F1 | Closed | Reopened zip: 23 files, none empty; parts list 6460 bytes; every fitted line has a part number |
| F2 | Closed in the files | Job file: 0.070 outer, 0.035 inner, ENIG; fab note states 2 oz / 1 oz. Build still needs the fab's confirmation |
| F3 | Closed | Drill file: only the 2.6 and 2.9 mm holes are component holes; NT1-NT3 are 0.2 mm vias |
| F4 | Closed | Coating note, drawing and coordinate list in the zip; U1 marked as essential |
| F5 | Partly | Area down, length not. See Gate drive |
| F6 | Closed on paper | C22 = 220 pF C0G; recalculated below. Needs firmware and a bench test |
| F7 | Closed | No plane web below 0.19 mm in my check; old spots gone |
| F8 | Closed | SPx/SNx median spacing 0.40-0.41 mm; enclosed 22 / 6 / 11 mm2 for A / B / C (B1: 33 / 21 / 126). DC tap error in my copper model under 0.1 % |
| F9 | Partly | R40-R51, C83, C49 fixed. Pad-edge contact still unequal: R31 8/50 %, C54 8/36, C37 13/43, C51 13/42, C36 8/29 |
| F10 | Mostly closed | D8 is about 4 mm from J7 and correct; CANH/CANL now both on In5, median spacing 0.4-0.6 mm. The end near D4/U6 is not a pair |
| F11 | Closed, with a limit | R58 330 ohm. Calculated gate input: 2.78 V with one joint, 2.35 V with two, about 2.0 V with three (needs 2.0). Two joints at most |
| F12 | Closed | Pad 4.6 x 4.975 mm, offset 0.188 mm towards pin 12, nine paste windows, as TI's drawing |
| F13 | Closed | Critical signals within 4.7 mm of a ground pad; DVDD and VBUS 9.7 mm |
| F14 | Closed | DMP1-12 in the HV class; smallest DMP gap 0.20 mm |
| F15 | Closed | Job file names match the files |
| F16 | Mostly closed | Driver slot 7.3 -> 3.8 mm. A 6.3 mm slot remains at the VBUS vias beside J1 (91.5, 69.9) |
| F17 | Open, bench item | Estimate only |

## New findings in B2

- **N1 (medium). The buck switch node got longer.** The only link from U1 pin 42 to D2 and L1 is two 0.2 mm vias and 8.2 mm of 0.3 mm track on In5, (92.9, 115.5) to (97.5, 112.5); B1 had 2.3 mm there. The bootstrap capacitor C32 now returns to the pin through the L1 pad, D2 and that track. TI asks for these to be short. It should run at this load, but expect more noise. Fix: restore the B1 link beside C32.
- **N2 (medium). Conflicting gate-current instructions** (before order, item 3).
- **N3 (low). D1 stands off 54 V**, but the notes allow regeneration up to 57 V and a full battery is 54.6 V. Breakdown starts near 60 V, so this is leakage and margin, not conduction. Set the bench bus to 54 V or less.
- **N4 (low). R52-R57 have no reference on the silkscreen**, yet they are meant to be exchanged by hand. Use the coordinate list.
- **N5 (low). R40-R51 at full power:** 0.48 W calculated by the designer against 0.5 W at 70 C. Fine at the bench, no margin on a robot.
- Phase B high-side loop grew: gate 33 -> 42 mm.

Checked and clean: ERC 0, DRC 0 and 0 parity (my rerun); Gerber and drill connectivity 579 pads, 136 nets, no opens, only the intended GND-SNA/SNB/SNC ties; plane voids otherwise small; decoupling distances unchanged at 0.9-3.9 mm; copper paths unchanged (VBUS 1.00 / 1.15 / 1.05 mOhm, GND 0.22-0.26, phases 0.21-0.22; hottest single via 5.7-6.9 A if all 55 A goes to one phase); 9 / 9 / 4 thermal vias under U1 / U3 / U6.
New parts: R52-R57 are in series between driver and gate on all six lines, one per MOSFET, close to it, on the motor side. R58 is between JP2 and STOP_IN. D8 pins 1/2/3 = CANH/CANL/GND, bidirectional, pin 1 mark right.

## Phase A gate drive

- Lengths: GHA 60 mm with 58 mm return, GLA 48 with 47. Areas 34 and 26 mm2 by my method. Between copper planes, inductance follows length, so I agree it stays near 30 nH.
- With Ciss 5.5 nF, critical damping needs about 4.7 ohm in total. The MOSFET has 0.95 ohm. Damping ratio: 0 ohm 0.20 (about 50 % overshoot), 3.3 ohm 0.91, 4.7 ohm 1.21.
- **Turn-on by dV/dt.** The current pushed into the off gate is about equal to the drive current of the switching gate. Estimated gate rise from resistance alone (typical charge values):

| Drive current | dV/dt | 0 ohm | 3.3 ohm | 4.7 ohm |
|---|---|---|---|---|
| 150 mA | 0.5 V/ns | 0.14 V | 0.64 V | 0.85 V |
| 300 mA | 1.0 V/ns | 0.28 V | 1.3 V | 1.7 V |
| 550 mA | 1.8 V/ns | 0.5 V | 2.3 V | 3.1 V |

  Threshold is 2.5 V minimum at 25 C and falls with heat. So the resistor damps ringing but makes this worse: it is only acceptable together with low drive current.
- Resistor rating: average gate power is at most 27-35 mW per MOSFET at 32 kHz, against 62.5 mW for an 0402. Peak at 300 mA is 0.3-0.4 W for about 0.25 us; at the 2 A reset setting it would be 13-19 W. The Yageo sheet I opened gives no pulse curve, so the high-current case is not verified.
- Dead time: the driver watches the gate voltage at its own pins, and at 300 mA the real gate is about 1.7 V higher. Set 200-400 ns instead of the 100 ns default. Full charge at 150 mA takes about 0.66 us, so leave TDRIVE at 2-4 us.

**Judgement: adequate for a bench prototype** with 3.3 ohm on R52/R53, source 100-150 mA, sink 300 mA or less, dead time 200-400 ns, and low current. It is not evidence for full power: slower edges mean the notes' switching losses (calculated at 0.6/1.2 A) no longer hold.

Measure first, on phase A at 12-24 V: (1) low-side gate-source voltage at the MOSFET while the high side turns on; stay under about 1 V; (2) the same on the high side with a differential probe; (3) gate overshoot, below the 20 V limit; (4) both gates together for the real dead time; (5) phase-node edge and ringing; (6) supply current with no load, which shows shoot-through. Then repeat in steps to 48 V. Raise drive current only after that.

## Overvoltage trip

- 4.75 kohm x 220 pF = 1.05 us. Delay from 62 V: 1.4 us with 0.4 us of other delays, 1.7 us with 0.7. The claimed 1.4-1.6 us is reasonable; the other delays are assumed. Low gate drive current adds to them.
- Peak with 82 uF: 63.0-63.2 V at 55 A, 63.6-64.0 at 92 A, 65.0-65.6 at 174 A. With less capacitance up to about 67-68 V. Below 80 V.
- **The 1.1 V margin is for a 58 V bus, not 57 V.** At 57 V with full ripple (5.9 V peak to peak at 65 A) the nominal margin is 2.1 V. Tolerances (3.3 V rail 1.5 %: 0.93 V; divider 0.12; comparator 0.19; DAC about 0.1, assumed) leave **0.8 V worst case**. Acceptable but thin for full power. At bench current (ripple about 0.3 V) it is 4.7 V nominal, 3.4 V worst case.
- 10 V ringing at 3 MHz would read as about 0.5 V. Use comparator hysteresis and blanking.

## Parts list

Exact part number, value, voltage and package confirmed by me on distributor records or maker sheets (more than 25 lines): R1, R2, R3-R5, R9, R10, R11, R16/R35, C22, C23/C25/C26, C24, C27/C33, C30 group, C34, C36/C40, C44 group, D2, D3, D4/D8, D6/D7, FB1, TH1-TH3, U2, U3, U6, U7, J7/J8, U1 (TI table), U4/U5 (MPS table).

| Part | Result |
|---|---|
| C1 group, TDK C3225X7S2A475K200AE | 4.7 uF, 100 V, X7S, 1210, about 2.3 mm maximum, in production |
| C24, C27, C33 | 100 V X7R. Match |
| R1, R9 (across the bus) | 75 V rated. Enough for 57 V and the calculated peaks |
| Q1-Q6 | Type and footprint match Infineon; the ordering suffix ATMA1 I did not confirm |
| R3-R5 | 0.5 mOhm, 3 W. Vishay allows +/-400 ppm/K at this value, so current reading drifts with heat |
| D1 | 54 V, 87.1 V at 57.5 A, SMC, 2.42 mm on a distributor page; Littelfuse's own sheet still not opened |
| D8 | ESD2CANFD24DBZR, SOT-23, 24 V. Match |
| L1, NRS6028T101MMGJV | 100 uH, 650 mA saturation, 2.8 mm maximum (limit 3.0), active. Footprint equals the maker's land for the same-size NR6028 (1.6 / 4.7 / 5.7); the NRS sheet itself was not opened |
| Y1, NDK STD-CRG-2 | 3225, 8 pF; 10 pF load capacitors fit |
| R40-R51, ERJP06J5R6V | 5.6 ohm, 0.5 W, 0805. The sheet shows no pulse curve for this type. Live plugging would put up to about 530 W peak on each for microseconds: unverified, and forbidden anyway |

## Checklist for B2

| # | Point | Result |
|---|---|---|
| 1 | Combine chips | Cannot tell (prices and stock not checked) |
| 2 | Test points | Pass |
| 3 | Programming | Pass on paper; no bootloader yet |
| 4 | DNP | Pass; not in placement, marked in the list |
| 5 | DFM | Pass with a condition: via ring answer. At the limit: gap 0.150, mask web 0.20 mm |
| 6 | Orientation marks | Marks pass; rotations open |
| 7 | Edge | Pass; only J1-J4, J7, J8 and screw holes within 2.5 mm |
| 8 | Thermal relief | Partial (F9) |
| 9 | Decoupling | Pass |
| 10 | Hardware | Pass; no copper change at the holes |
| 11 | Leftover copper | Pass; DRC shows no dangling items |
| 12 | EMC | Partial: long phase A gate lines, N1. Only measurable at the bench |
| 13 | Rules changed | Pass; board rules, class values and severities identical to B1, no exclusions; 18 nets added to classes |
| 14 | Independent review | This file |

## Not checked
Temperatures, EMC, mechanical fit, stock, price, fab acceptance, assembler rotations, firmware, IPC texts.
