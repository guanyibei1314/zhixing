# Independent review (point 14): knee_drive

Reviewer did not design the board. Desk review only: files, my own scripts and data sheets. **Nothing was measured, built, ordered or sent to a vendor.** Design files were not changed (board copy md5 f271745b... equals the original).

Independence limit: /home/claude/calc-3253/pcb.md, which I was given as "requirements", is word for word the same file as out/drive_board_notes.md. So I had seen the designer's explanations before forming my view. I treated them as claims and re-derived what follows with my own scripts (review14/scripts); I did not run the designer's scripts.

## Verdict: only after the listed fixes

Must be done before ordering: F1, F2, F3, F4 (cheap, mostly files). F5 needs an owner decision: re-place/re-route phase A (recommended), or accept it in writing with the bench limits given. F6-F9 should go in the same revision.
Separately, the board must not be connected to a battery until the power-board items exist (precharge, brake resistor or equivalent, fuse, reverse-polarity protection, no live plugging).

## Findings by severity

### Blocking (before order)

**F1. The parts list in the fab zip is empty.** `knee_drive_BOM_REVIEW_ONLY.csv` inside the zip is 0 bytes; the copy on disk is 3524 bytes. Cause: export.py zips before the CSV file is closed. Also 28 of 53 lines have no part number, including C27, C33, C24 (100 V parts on the bus/charge pump). The crystal Y1 has only "CL 8 pF" and D3 only "green 0603".
Fix: close the file before zipping, re-export, open the zip and check; choose full part numbers (voltage and dielectric) for every fitted line.

**F2. The files describe a 1 oz board, not 2 oz.** The KiCad stackup and the Gerber job file give 0.035 mm copper on all 8 layers, finish "None". The design needs 2 oz outer. The fab's page says inner copper is 0.5 oz by default, so inner weight must be stated too.
Effect, my DC model (80 C, 55 A in one path): VBUS from J1 to a high-side FET 1.00-1.15 mOhm with 2 oz/1 oz, 1.93-2.22 mOhm with 1 oz/0.5 oz, i.e. 3.0-3.5 W against 5.8-6.7 W.
Fix: set 0.070 outer / 0.035 inner in the stackup, use a layer build the fab really offers, and add a fab note: 8 layers, 1.6 mm, 2 oz outer, 1 oz inner, finish, mask colour, filled and capped vias, IPC-6012 class 2.

**F3. Three Kelvin tie holes break the fab's 2 oz ring rule.** NT1 (117.31, 104.15), NT2 (95.85, 117.31), NT3 (82.69, 95.85): 0.3 mm hole in a 0.6 mm pad, ring 0.15 mm nominal (0.149 measured in the Gerber). They are footprint pads, and the drill file labels them "ComponentDrill", so the 0.254 mm rule for plated component holes applies as written.
Fix: replace each with a normal via plus a surface net tie, or enlarge the pad to at least 0.81 mm and recheck its gap to the SPx pad.

**F4. Conformal coating is required but is not in the fab/assembly package.** Exposed copper gaps at U1 are 0.25 mm between VBUS, VCP, CPH, GHx and PHx pins. The project's own table asks 0.5 mm for uncoated terminals at 51-100 V. Under mask, the smallest high-voltage gap is 0.20 mm, against 0.13 mm (coated outer) and 0.10 mm (inner). These IPC-2221 values are second hand.
Fix: add a coating note and drawing (keep-outs: both encoders, connectors, J6, test pads).

### High

**F5. Phase A gate loops are three to four times longer than the others.** From the board tracks:

| Phase | GHx / SHx length mm | loop area mm2 | GLx / SPx length mm | loop area mm2 |
|---|---|---|---|---|
| A | 55.7 / 49.3 | 152 | 48.0 / 41.8 | 102 |
| B | 33.1 / 20.7 | 2 | 14.2 / 16.1 | 34 |
| C | 17.4 / 18.1 | 11 | 25.5 / 18.7 | 1 |

Gate and return run on different layers (In3/In5) and apart. TI's layout guide says to minimise these loops. Estimate, not measurement: about 26 nH for the A high-side loop; with 5.5 nF Ciss and 0.95 Ohm internal gate resistance it is underdamped below about 4 Ohm total. The driver resets to its maximum 1 A / 2 A setting. There is no gate resistor footprint, so drive current is the only tuning knob.
Fix: move U1, or route GHA with PH_A and GLA with SPA as adjacent pairs on neighbouring layers; add 0402 gate resistor footprints (0 Ohm fitted). If ordered as is: IDRIVE at 50-150 mA class for first switching, gate and phase waveforms on phase A first, current limited supply.

**F6. The overvoltage chain is about five times slower than claimed.** The notes say about 1 us. R1 || R2 = 4.75 kOhm with C22 = 1 nF is a 4.75 us filter. With the designer's 82 uF: about 5-6 us after the bus passes 62 V; peak 65.7 V at 55 A, 67.9 V at 92 A, 72.0 V at 174 A regenerated current. That is under 80 V, but the claimed 64-65 V stop is not supported above about 50 A.
80 V is the absolute maximum of both the MOSFETs and the driver VM pin. The TVS is listed at 87.1 V clamp at 57.5 A, so it does not protect them at high current. The chain also needs firmware.
Fix: C22 to 100-220 pF (0.5-1 us) and correct the notes. Keep the brake resistor on the power board as a condition.

### Medium

**F7. Thin copper webs that the DRC report understates.** The claim "narrowest about 0.18 mm" is wrong for the board as a whole. Measured in the Gerbers and confirmed in KiCad's own zone fill for the inner layers: 0.088 mm at (76.74, 80.89) and 0.108 mm at (101.69, 108.70) on In2/In4; 0.116 mm on In2 beside each net tie; Gerber only: 0.064 mm F.Cu at (89.14, 125.22), 0.097 mm B.Cu at (106.99, 115.70). Fab minimum is 0.15 mm on 2 oz multilayer, 0.09 mm on 1 oz. All have wide parallel copper, so the risk is loose slivers and etch defects, not lost connection.
Fix: raise zone minimum width to 0.20 mm and refill, or add copper keep-outs at these spots.

**F8. Shunt sense pairs are not routed as pairs.** SPC (In5) and SNC (23 mm on F.Cu) enclose about 126 mm2 beside phase C; A 33, B 21 mm2. DC tapping is good: my copper model gives a tap error of 0.3 % or less. The risk is switching pickup in current readings and trips.
Fix: route SPx/SNx together on one layer over ground; sample mid-PWM; use comparator blanking.

**F9. Tombstoning and hand-solder risk (point 8 left open by the designer).** Copper contact is very unequal: R40-R51 (4 % of the pad edge against 21-43 % on GND), C83 (8 / 58), C54 (8 / 52), C49 (8 / 48), C51, C37, R13, C44.
Fix: thermal spokes on the GND pads of these small parts. J1, J2-J4 are solid by intent and need a preheater.

**F10. CAN protection and routing.** ESD part D4 sits at (120.5, 82.5), about 40 mm from J7. CANH runs on In3 and CANL on In5, with the 3.3 V plane between them, for 30-40 mm. Short enough for 5 Mbit/s, but poor for emissions and ESD.
Fix: a second ESD part at J7; route the pair on one layer.

**F11. JP2 joins the board's +5 V straight to the daisy-chained STOP wire.** Two joints with JP2 closed would tie their 5 V supplies together.
Fix: series resistor of a few hundred ohms, or a diode, in the JP2 path; bus rule of one source only.

### Low

- F12. Driver land pattern: U1 uses a 5.15 x 5.15 mm thermal pad; TI's drawing RGZ0048L has 4.6 x 4.975 mm, offset 0.188 mm. No overlap with other pins found. Use TI's pattern.
- F13. Ground test point far from: SOB 16 mm, CAN_TXD 15, nFAULT 14, +5V 14, SOA 13, DRV_EN and SOC 11.
- F14. Nets DMP1-12 are not in the HV class; DMP1 is 0.175 mm from +3V3 near (112.0, 116.3), below the HV class value of 0.20.
- F15. The Gerber job file lists file names without the "_REVIEW_ONLY" suffix, so names do not match.
- F16. A 7.3 mm slot in both ground planes at (82.3, 114.5) from a row of gate vias. Spread the vias.
- F17. The rotor encoder U5 is about 13-15 mm from the 55 A lead pads. Rough estimate 0.4-0.5 mT against 18-38 mT, possibly around 1 degree mechanical. Check angle against bus current on the bench.

## The two open questions

**(a) Does the 0.254 mm ring rule apply to vias?** By the fab's own categories, no; no page says so in one explicit sentence for 2 oz.
- https://jlcpcb.com/capabilities/pcb-capabilities : row "PTH annular ring", multilayer, "2 oz: 0.254 mm or above". A separate row gives multilayer vias 0.15 mm hole / 0.25 mm diameter (a 0.05 mm ring) with no copper-weight condition. The page also lists "Via hole to Track" (0.2 mm) and "PTH to Track" (0.28 mm) separately.
- https://www.jlc.com/portal/vtechnology.html : the same ring row is titled for plated *component* holes (插件孔), and vias (过孔) have their own row. This page currently shows only the 1 oz ring figures.
My reading: 0.45/0.2 mm vias (ring 0.125 mm nominal) are inside the via limits. With the page's +/-0.075 mm hole position tolerance about 0.05 mm remains. Put the question in the order notes and get a written yes; until then this is an inference. The rule does apply to NT1-NT3 (F3).

**(b) The five DRC warnings.** I reproduced all five.
- In5, 0.0088 mm: false report, agreed. At the reported spot the narrowest copper is 0.181 mm; In5 ground does not separate at any width below 0.19 mm.
- The four on In2/In4 (0.1786, 0.1877) are real, harmless electrically, and incomplete: see F7.

## Verified: ERC, DRC, netlist

- kicad-cli 9.0.9: ERC 0. DRC 0 errors, 5 warnings, 0 unconnected, 37 parity warnings (only the "exclude from BOM" flag).
- Gerber plus drill connectivity against a netlist I exported from the schematic: 560 pads, 129 nets, no opens; the only shorts are GND-SNA-SNB-SNC, the intended net ties.
- Not done: a zone refill before DRC (this kicad-cli has no such option).

## Checklist

| # | Point | Result | Evidence |
|---|---|---|---|
| 1 | Combine chips | Cannot tell | Options are listed by the designer; I did not check price or stock |
| 2 | Test points | Partial | 26 pads, all with mask openings; grounds far from several (F13) |
| 3 | Programming | Pass on paper | J6 pins 3V3, SWDIO, NRST, SWCLK, GND; BOOT0 pulled down and on TP20. Bootloader not written |
| 4 | DNP | Pass, except BOM | DNP parts absent from placement (156 parts, positions match); BOM in zip empty (F1) |
| 5 | DFM | **Fail** | F2, F3, F7. Passing: hole 0.20 (limit 0.15), hole to hole 0.43 (0.20), hole to other copper 0.28 (0.20), copper to edge 0.30, gap 0.153 (0.15, no margin), mask web 0.20 (0.20, no margin) |
| 6 | Orientation marks | Pass / open | Pin 1 and cathode marks right on U1-U7, Q1-Q6, D1-D4, D6, D7; + and - right at J1; no silk on pads. Placement rotations not checked against an assembler library |
| 7 | Edge | Pass | Within 2.5 mm: J1-J4, J7, J8 and the mounting holes only |
| 8 | Thermal relief | **Fail** | F9 |
| 9 | Decoupling | Pass | Nearest capacitor 0.9-3.9 mm from each supply pin; longest is C31 on the buck VCC, 3.9 mm |
| 10 | Hardware | Pass | Hole pads 5.4 mm, GND on all layers; planes cleared around them. Washer size taken from the designer |
| 11 | Leftover copper | Pass | DRC shows no dangling track or via |
| 12 | EMC | **Fail** | F5, F8, F10, F16 |
| 13 | Rules changed | Pass | Against the A5 rule file only via size, drill and ring changed (0.6/0.3 to 0.45/0.2). The approval itself I cannot confirm |
| 14 | Independent review | This file | |

## Pinouts and footprints

Checked against data sheets I opened, all pins match: DRV8353RS (TI SLVSDY6A), TCAN1462V-Q1, TLV755P, SN74LVC08A, ESD2CANFD24, MA600A (MPS rev 0.8, marked preliminary, distributor copy), BAV199 (older distributor copy), ISC016N08NM8SC (Infineon rev 1.2: pins 1-3 source, 4 gate, 5-8 drain, top tab = source), WSLP2512 (pads 3.05 x 3.68, gap 1.27, equal to Vishay's). STM32G474CEU6: against ST's pin data file on disk; analog, timer, SPI, FDCAN and comparator functions exist on the pins used. DFLS1100: pad sizes match; the sheet does not say which pad is the cathode, so that rests on the KiCad library.

Not opened: Littelfuse 5.0SMDJ54A (site refused; values from a distributor page, which gives a height of 2.42 mm), JST GH, NR6028T101M, BLM15, NCP15, TDK capacitors, crystal and LED (no part chosen).

## Critical paths

- High current (my DC model, 2 oz/1 oz, 80 C): GND shunt to J1 0.22-0.28 mOhm. Phase copper 0.21-0.22 mOhm, F.Cu only, 1.8-1.9 W at 92 A DC (about half at 65 A rms). 22 vias at J1 VBUS, 14 / 14 / 20 at Q1 / Q3 / Q5; hottest single via 6.0-6.9 A if all 55 A goes to one phase, about a third of that shared. Acceptable for 15 s by judgement; temperature not calculated.
- Bootstrap/charge pump: VCP-VDRAIN 1 uF, CPH-CPL 47 nF 100 V, buck BST 10 nF: values and places follow TI. VM bulk C28 + C29 is 9.4 uF nominal against TI's 10 uF minimum; the plane capacitors make up the rest.
- STOP/DRV_EN logic, from the schematic and TI's table:

| DRV_EN | STOP_IN | PWM | 3x mode result |
|---|---|---|---|
| 1 | 5 V | 0 / 1 | low side on / high side on |
| 1 | 0 V or broken | any | all low sides on (phases shorted) |
| 0 | any | any | all off, joint limp |

  U7 wiring is right; the shared INL net sits near 2.5 V with the driver's internal pull-downs. In the power-up 6x mode PWM = 1 turns both FETs off, so no shoot-through state exists.
- NTC inputs: 22 kOhm + BAV199 + 100 nF as described; polarity right. Encoder: SPI wiring, TEST to GND and floating pad follow MPS.
- Thermal vias: 9 x 0.3 mm under U1 and U3, 4 under U6. These are via-in-pad and need fill and cap; the fab lists that as default from 6 layers.

## Not checked

Junction temperatures, control loop, EMC levels, real hot-plug behaviour, mechanical fit and heights, assembler rotations, stock and prices, IPC/ISO texts (not available), firmware (none exists).
