# fix15: what was done about review findings F1-F17 (board rev B2)

All numbers are calculated or measured in the design files. **Nothing has been built, measured, ordered or sent to a vendor.** Files stay marked REVIEW ONLY.
Fallback (B1): `pcb-3253/backup_2026-12-29_B1/`. Working folder with all scripts: `pcb-3253/r15/`. review14 was not touched.

**State:** fully routed, 0 open. ERC 0. DRC 0 errors, 0 warnings, 0 unconnected, 0 schematic differences. Gerber plus drill connectivity against the schematic netlist (reviewer's method, run on the new files): 579 pads, 136 nets, no opens, only the intended GND-SNA/SNB/SNC ties. Design rules: 0 loosened against the frozen file.

| # | Claim checked | What changed | Evidence |
|---|---|---|---|
| F1 | True | Every file is closed before zipping; the zip is reopened and each file compared with the disk copy. Every fitted line has a full part number | 23 files, none empty; 55 BOM lines, 161 fitted parts, 161 placements |
| F2 | True, the board file had no stackup at all | 0.070 outer / 0.035 inner in the board file and job file; ENIG; fab note with 2 oz outer and 1 oz inner spelled out | JLC081621-7628, "Standard, 1.6 mm +/-10 %", read on https://jlcpcb.com/pcb-impedance-calculator (8 layers, 1.6, inner 1 oz, outer 2 oz). That page lists finished inner copper as 0.030 |
| F3 | True | NT1-NT3 are now ordinary 0.45/0.2 vias with a surface tie | no 0.3 mm hole in a 0.6 mm component pad left |
| F4 | True | Coating note, drawing (PDF) and coordinate list in the package | `knee_drive_coating_REVIEW_ONLY.pdf/.csv` |
| F5 | True for the area | U1 stays. Each gate line runs beside its return on one layer, 0.2 mm apart. R52-R57, 0402, 0 ohm fitted | table below, `checks/loops15.py` |
| F6 | True | C22 1 nF -> 220 pF C0G; notes corrected | from 62 V on the bus to low sides on: 1.4-1.6 us (was 3.3-4.6); peak 63.3-63.7 V at 55 A, 64.2-64.9 at 92 A, 66.0-67.5 at 174 A. `calc_ovp.py` |
| F7 | Webs true; proposed cause wrong: zone minimum width was already 0.20 | Webs came from small copper patches added after pouring and from tight via spacing. Slits are opened or bridged 0.3-0.5 mm wide, small keep-outs at pinches. The checker now measures edge to edge and finds pinches; on B1 it reproduces the reviewer's 0.088, 0.108, 0.116 and 0.064 | narrowest web per layer 0.194-0.199 mm, none under 0.15 (`checks/webs.py`, all 8 layers) |
| F8 | True | SPx/SNx run side by side | enclosed area A 22, B 6, C 11 mm2 (was 37, 21, 126) |
| F9 | True | 0.2 mm spokes or a single ground track on the named parts; 0.9 mm copper on the DMP side of R40-R51 | all named parts within my limit (difference <=0.25, contact <=0.40). **Six others are slightly over:** R31, C34, C48, C39, C52, C53, worst difference 0.30 |
| F10 | True | D8 (ESD2CANFD24) right behind J7; CANH/CANL side by side on In5 between J7 and J8 | the last ~10 mm from J8 to D4 and the transceiver is not run as a pair |
| F11 | True | R58, 330 ohm, in the JP2 path | STOP_N 2.8 V with one joint, 2.35 V with two, 2.0 V with three (gate needs 2.0): two joints at most, one source only |
| F12 | True | TI RGZ0048L thermal pad 4.6 x 4.975, offset 0.188, 9 paste windows | TI drawing 4223465/B. Perimeter pads left as they were |
| F13 | True | TP27 by the current, enable and fault pads; TP28 by CAN_TXD/RXD and +5V | at most 4.7 and 4.6 mm away |
| F14 | True | DMP1-12 and GHx_G in class HV, GLx_G in Gate | net classes in the project file, DRC clean |
| F15 | True | Names in the job file match | 15 of 15 listed files present in the zip |
| F16 | True | Driver vias staggered | longest slot there 3.8 mm (was 7.3). A 6.3 mm slot remains at the VBUS via column beside J1 (-8.5, -30.1) |
| F17 | Accepted as an estimate | Added to the bench list, with the gate waveform and 62 V trip tests | pcb.md section 9 |

## Gate loops (driver pin - resistor - gate - source - back; gross area, crossings do not cancel)

| Loop | B1 mm2 | B2 mm2 | Gate line mm, B1 -> B2 | L estimate nH, B1 -> B2 |
|---|---|---|---|---|
| A high | 156 | **33** | 56 -> 60 | 29 -> 31 |
| A low | 107 | **29** | 48 -> 48 | 29 -> 30 |
| B high | 7 | 20 | 33 -> 42 | 16 -> 22 |
| B low | 37 | 13 | 14 -> 20 | 13 -> 14 |
| C high | 12 | 13 | 17 -> 24 | 12 -> 15 |
| C low | 20 | 20 | 26 -> 32 | 15 -> 19 |

**The area target is met, the inductance is not better.** The lines lie between copper planes, so by my formula their inductance follows length, not the gap between them, and lengths grew slightly. B high got larger. With 5.5 nF, phase A is underdamped below about 4.7 ohm total. First switching: IDRIVE 50-150 mA class, current-limited supply, phase A first; 3.3-4.7 ohm in R52/R53 is the first value to try.

## 62 V trip, noise

At 54.6 V bus with 65 A ripple the margin is 4.5 V (214 mV at the pin). At 58 V it is 1.1 V, about the same as the threshold error (VDDA 1.5 %: 0.9 V, resistors 0.12 V, comparator offset 0.2 V). So the regeneration limit in the notes went from 58 V to at most 57 V. The delay includes 0.5 us assumed for comparator, timer, driver and MOSFET.

## Parts moved or added (mm from board centre; +y is towards J3)

| Part | Position | Side | Height |
|---|---|---|---|
| R10 (moved from -3.46, 23.05) | -5.30, 24.10 | motor | 0402, about 0.4 |
| NT1 / NT2 / NT3 (moved 0.05) | 17.36, 4.15 / -4.15, 17.36 / -17.36, -4.15 | cover | copper only |
| R52 GHA, R53 GLA | 28.30, -6.90 / 18.90, 7.20 | motor | about 0.4 |
| R54 GHB, R55 GLB | 6.90, 28.30 / -5.35, 20.60 | motor | about 0.4 |
| R56 GHC, R57 GLC | -28.30, 6.90 / -19.50, -6.60 | motor | about 0.4 |
| R58 | -11.10, -25.60 | motor | 0603, about 0.5 |
| D8 | -13.30, -23.65 | cover, outside the bosses | SOT-23, about 1.1 |
| TP27, TP28 | -15.00, 2.20 / 8.20, -11.60 | motor | copper only |

Heights are typical package values, not read from drawings. Everything else, including U1 and all parts on the fixed list, is where it was.
VBUS vias: 17 (was 20) in the phase C pour, 4 (was 6, two of them small) in the outer phase B pour, others unchanged; the thinnest supply group at a high-side FET is still 14.

## Part numbers

Every fitted line was checked on a distributor record or data sheet, named line by line in the BOM. None left unverified. Stock, price and lead time were not checked. Corrected: L1 NR6028T101M is obsolete, now NRS6028T101MMGJV (same size, 2.80 mm, active); encoder is MA600AGQE-0000-Z (data sheet still preliminary). DNP lines have no part chosen except as noted in the schematic.

## Still open

1. Written fab answer on the 0.254 mm ring rule for 0.45/0.2 vias on 2 oz (question is in the fab note, not sent).
2. Two values sit exactly on the fab limit: spacing 0.150 mm, solder mask web 0.20 mm.
3. Power-board conditions (precharge, brake resistor, fuse, reverse polarity, no live plugging) are unchanged and still required before a battery is connected.
4. B2 itself has not been reviewed by anyone else.
5. Placement rotations are not checked against an assembler library.

---

# B3: small revision after the second review (review15)

Backup of B2: `backup_2026-12-29_B2/`. The board was not re-routed; the saved routing was reused with the local edits below and the pours refilled. No rule loosened. Nothing built, measured, ordered or sent. Statements above about B2 are superseded where this section differs (R52/R53 value, trip margin, bench settings, part count per line).

| Item | Change | Evidence |
|---|---|---|
| N1 buck switch node | U1 pin 42 via (-7.1, 15.5) -> In5 2.6 mm -> new 0.45/0.2 via (-5.2, 17.3) -> B.Cu 1.6 mm to the C32/L1 track. The 8.2 mm In5 detour and its via at (-2.5, 12.5) are gone; D2 stays on its B.Cu link to L1 | net length 15.4 -> 11.1 mm |
| ... price of it | The B1 spot (-5.4, 17.3) is now taken by the phase B sense lines, so the via sits 0.2 mm beside it. SNB steps round it on In3 (+1.2 mm); one of two VIN vias beside C33 removed (the one at -6.5, 15.2 stays, as in B1) | phase B sense loop 6 -> 8 mm2; SNB passes one layer pair away from the switch track, 3V3 plane between |
| R52, R53 | 3.3 ohm 1 %, Vishay RCS04023R30FKED, anti-surge 0402, 0.2 W. Spare 4.7 ohm: RCS04024R70FKED. R54-R57 stay 0 ohm | DigiKey 5867422, LCSC C2103244; Vishay 20065 (11-Jun-2025) page 5 has a pulse curve: continuous pulses, 0402, 1 us, about 33 W read from the chart. Need: about 0.3 W at 300 mA, about 13 W at the 2 A reset value |
| Bench settings | 600/1200 mA removed. Source 100-150, sink <= 300 mA, dead time 200-400 ns, 12-24 V, no motor, gate below about 1 V | registers 0x02=0x020, 0x03=0x323, 0x04=0x723, 0x05=0x326, from SLVSDY6A tables 14-17; pcb.md sections 5 and 9 |
| Limits | Bench bus <= 54 V, no battery, no live plugging, coating before full bus voltage | pcb.md section 9 |
| Trip margin | 1.1 V is at 58 V; 57 V gives 2.1 V nominal, about 0.8 V worst case with full ripple | pcb.md section 5 |
| Fuse (off board) | At least 80 V DC, 40-50 A slow, settle by measurement. 58 V example dropped; no 80 V part chosen | pcb.md section 5 |
| Silkscreen | R52-R57 named, 1.0 mm high, 0.15 mm line. R55's name is 2.5 mm from the part, the others 1.3-1.8 mm | DRC 0 silk warnings |
| Thermal balance | C37, C51 now hang on one short ground track. C54 is within my limit. **R31 not improved** (its contact is via and track, not spokes). C36 left alone: its own ground track is 1.7 mm and it is the 3.3 V output capacitor | c08: six parts still over my limit, unchanged list |
| Fab note | Written yes on vias and on the 2 oz / 1 oz build required before the order; rotations to be checked in the assembler's preview | FAB_NOTE_REVIEW_ONLY.txt |

## Copper diff B3 against B2 (Gerbers, `r15/copper_diff.py`; mm from board centre)

| Layer | Where | Area mm2 | Why |
|---|---|---|---|
| B | x -6.7..-4.3, y 15.9..18.5 | 0.75 | N1 |
| F, In1, In4, In6 | x -7.0..-4.7, y 15.6..17.8 | 0.8-0.9 each | N1 via holes in pours |
| In2 | x -5.6..-4.8, y 16.9..17.8 | 0.42 | N1 via |
| In3 | x -7.0..-4.1, y 15.6..18.1 | 2.18 | N1, SNB step |
| In5 | x -7.5..-1.9, y 12.1..17.8 | 4.14 | N1 link, detour removed |
| all | x -3.0..-2.0, y 12.0..13.0 | 0.35-0.41 each (In5 within the row above) | old via gone |
| B | x -11.4..-9.3, y -12.4..-9.7 | 1.47 | C37 ground spokes |
| B | x 3.0..4.1, y -18.1..-17.0 | 0.22 | C51 ground spokes |

Drills: removed 0.2 mm at (-6.5, 16.22) and (-2.5, 12.5); added 0.2 mm at (-5.2, 17.3). No other copper differs. No part moved.

**Checks, run once on the final files:** ERC 0; DRC 0 errors, 0 warnings, 0 unconnected, 0 schematic differences; webs none under 0.19 mm; Gerber connectivity 579 pads, 136 nets, no opens, only the intended ties; zip reopened, 23 files, none empty, names match; 56 BOM lines, 161 fitted parts.
