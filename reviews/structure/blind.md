# Blind structural review, phase 1 (no other analysis opened)
Geometry: frozen design, STEP exported from my copy. Units N, mm, MPa. Nothing in the design was changed.
Status: written from the runs that finished. A restart lost the finer contact runs, the finer main-housing runs and the fall model.
Labels: [CONV] converged on 2+ meshes; [1 MESH] one mesh only; [HAND] hand calculation; [ASSUMED] not sourced.

## 1. Loads
| Case | Value | Source |
|---|---|---|
| Peak torque | 140 N·m either way; stage-2 sun 24.8, ring 115.2; pin force 1795 N per planet if equally shared | tooth counts |
| Shock / end stop | 2 x = 280 N·m (load list 4, 6); accepted, not re-derived | list |
| Planet sharing | 1.25 on the worst of 4 planets | [ASSUMED], my recollection of IEC 61400-4; the reports I could open confirm only 1.10 for 3 planets |
| Leg | 1000 N radial, 60 + 45 N·m tipping, 150 N axial, plus 5.6 N·m seat offset = 111 N·m at the bearing | list 3; the 60 mm offset is the list's assumption |
| Walking | 40-50 N·m; 55 N·m tipping | list 2, 3 |
| Fall | 5 kN on the rim | list 5 |
| Friction | 0.10-0.15 joints, 0.12 threads and pin | [ASSUMED] |
Dispute: the 45 N·m sideways part adds directly to the 60 N·m. An analysis using only the radial force and torque misses most of the bearing load.

## 2. Limits
- 7075-T6: yield 503, ultimate 572, fatigue 159 at 5e8 reversed cycles (typical values, not design minima): quickparts.com Aluminum-7075.pdf. Large bar will be lower.
- Hard anodised and sealed 7075-T6: about 180 at 1e7 reversed cycles, against about 275 bare: pmc.ncbi.nlm.nih.gov/articles/PMC9920401
- 7075-T6 is susceptible to stress corrosion in the short-transverse direction: ntrs.nasa.gov 19720022809. No threshold value found.
- RA5008C: C 5.10 kN, C0 7.19 kN, pitch 57 mm: tech.thk.com en_a18_034.pdf. Static safety at least 2, at least 5 with impacts: THK selection page 0002. P0 formula from memory; page gave only X0=1, Y0=0.44.
- 6706: C 1.45 kN, C0 0.95 kN: jtekt.co.jp. K12x15x10: C0 1394 lb = 6.2 kN: RS 0587883.
- Dowels, double shear 5.5 / 13 / 22 / 31 kN for 2 / 3 / 4 / 5 mm (DIN 6325): hpceurope TechGoupilles.pdf
- From memory, unsourced: ISO 286 limits, 100Cr6 1700 yield (also in the design file), sigma_Hlim 1500 for carburised gears, 42CrMo4 core yield about 900, M4 8.8 preload 4.05 kN.

## 3. Method
Own gmsh C3D10 meshes, CalculiX 2.21, own load integration and result reader.
- Carrier: 90 degree sector with cyclic symmetry, pin and support ring. (a) glued; (b) contact, friction 0.12, press interference 48 um.
- Under pure torque the support ring is free to turn (its bearing carries no torque), so each pin is a cantilever from its 8 mm neck.
- Front housing: whole part; dowel forces taken from the ring model; held at the thigh M4 threads. Sharp corners as drawn, then 0.5 mm radii.
- Ring gear 2: own 2D plane-strain solver, compression-only contact at dowels and bore.
- Clamp ring: own axisymmetric contact model, countersinks left out.

## 4. Balance
| Model | Applied | Reaction |
|---|---|---|
| Front housing, torque | 140.0 N·m | -140.0 |
| Front housing, leg | 1000 N radial, 259 N axial, 49.55 N·m about origin | equal and opposite |
| Main housing | 24.79 N·m; 1000 N; 5000 N | equal and opposite |
| Ring gear 2 | 114.3 N·m | -114.3 |
| Carrier contact | 139.7 N·m | -142.5 / +134.5, with a false -3.9 at zero torque: 3 % error, cause not found |
| Carrier glued | 139.7 N·m | torque balance not extracted |
Leg case carries 259 N axial, not 150: my split of the tipping couple leaves about 109 N extra. Effect on the lip is small.

## 5. Results and mesh study
| Item | Meshes | Values | Verdict |
|---|---|---|---|
| Ring 2 steel between tooth space and dowel groove | geometry | 0.186 (0 deg), 0.191 (45, 315), 0.257 (90, 270), 0.418, 0.701 mm; rim elsewhere 1.686 | measured |
| Same, section stress at 0 deg, 140 N·m | 0.06 / 0.03 mm | 355 / 353 | [CONV], two meshes; third timed out |
| Same, web at 270 deg | 0.06 / 0.03 | 425 / 436 | [CONV] two meshes |
| Same, worst over clearance and pin fit | 0.04 | 309 to 639 | sweep |
| Same, 2.5 x (shock x sharing) | 0.04 | 848 (0 deg), 1034 (270 deg) | sweep |
| Local root corner peak at 0 deg | 0.08 / 0.04; 0.06 / 0.03 | 727 / 909; 782 / 991 | singular, not used |
| Ring 2 dowel forces, 140 N·m | 0.08 / 0.04 | 4 loaded pins about 1000 N (1460-1560 with 23 um radial gap), even share 416 | [CONV] |
| Front housing dowel groove, 140 | 0.7 / 0.4 / 0.4 with radii | 188 / 192 / 192 | [CONV] |
| Front housing window corner, sharp | 0.7 / 0.4 | 252 / 316 | singular |
| Front housing window corner, R0.5 | 0.4 | 329; 654 at 280 + leg | [1 MESH] |
| Bearing seat lip, 111 N·m | 0.7 / 0.4 / 0.4 | 112 / 123 / 117; hand 103 nominal | sharp corner, low anyway |
| Ring bore 69.2 out of round, 140 | 0.7 / 0.4 | -19 to +31 um radial | [CONV] |
| Carrier hole, glued, torque only | 0.9 / 0.5 / 0.3 | 70 / 79 / 101 | not converged; unrealistic joint |
| Carrier back face, glued | 0.9 / 0.5 / 0.3 | 109 / 127 / 122 | [CONV] about 125 |
| Pin tilt at 140, glued | 0.9 / 0.5 / 0.3 | 0.79 / 0.83 / 0.83 mrad | [CONV], lower bound |
| Pin tilt with contact | 0.8 | +1.75 / -1.60 at +/-140; 4.67 mrad at 2.5 x | [1 MESH] |
| Carrier hole hoop from press, 48 um | 0.8 | median 239, 95th percentile 333; hand 278-345 | [1 MESH] + [HAND] agree |
| Carrier hole peak von Mises | 0.8 | 527 press, 617 at 2.5 x | at sharp floor / mouth edge, [1 MESH] |
| Journal 50 bulge beside each pin, 48 um | 0.8 | 32 um radial; about 16 at the minimum 24 um by scaling | [1 MESH] |
| Main housing, rear reaction | 0.5 | 71 | [1 MESH] |
| Main housing, 1000 N at 6706 | 0.5 | 68 | [1 MESH] |
| Main housing, fall 5 kN on a bare edge | 0.5 | 1922 | not credible: no stator or bulkhead behind it |
| Clamp ring share reaching the bearing | 5 / 10 / 20 per mm | 3386 / 3447 / 3447 of 5547 N | [CONV]; its stress is singular |
Discarded: pin fillet stress in the contact run (1324-1408). It comes from my temperature method switching on inside one element layer. The planet pin therefore has only a hand value.

## 6. Hand values and margins
| Item | Value | Limit | Margin |
|---|---|---|---|
| Ring 2 web, 2.5 x | 1034 | about 900 yield [memory] | 0.87 |
| Ring 2 web, 140 | 309-639 | same | 1.4-2.9 static; fatigue not shown |
| Press fit bulge | 16-32 um radial | journal h5 band is 11 um on diameter | exceeds the fit |
| RA5008 landing | P0 4947 N | 7190 N | fs 1.45; THK asks 2, or 5 with impacts |
| RA5008 walking | P0 2456 N | 7190 N | fs 2.9 |
| Inner ring clamp opens | 45 N·m | 111 landing, 55 walking | 0.41 / 0.82 |
| M2 clamp screw pull if screws carry it all | 1183 N | 1325 N yield | 1.12 |
| Shank flange friction, M4 8.8 | 55-83 N·m | 140 / 280 | 0.4-0.6 / 0.2-0.3 |
| Shank dowels alone, 280 | bearing 167, shear use 0.38 | 503 | 3.0 |
| Thigh flange friction, 8.8 | 118-177 N·m | 140 | 0.84-1.27 |
| Stage-2 pin neck, 2.5 x | 548 nominal, 876 with Kt 1.6 | 1700 | 1.9 |
| Pin socket edge, 2.5 x, no shoulder help | 752 | 503 | 0.67, pessimistic |
| Stage-1 pin (4 mm, 2.65 mm deep), 2.5 x | bending 769; socket edge 1532 | 1700 bending; socket limit not set | 2.2 bending |
| Sun/planet flank, 140 with factors 1.25 x 1.3 x 1.05 | 1790 | 1500 endurance [memory] | 0.84 endurance; finite life not worked out |
| Same at 40 N·m | 957 | 1500 | 1.57 |
| Front housing groove, 280 + leg | 383 | 503 | 1.31 |
| Front housing window R0.5, 280 + leg | 654 local elastic | 503 | 0.77 local |
| Needle K12, 2.5 x | 4487 N | 6200 N | 1.38 |
| Front M2.5 joint, 5 kN fall | 1406 N per screw | 2725 N preload | 1.9 |
| Heat, +60 K | seat 66 opens 48 um; axial stack loses 15 um | - | bearing grip lost |
| M4 insert wall, front housing | about 1.05 mm each side (insert thread about 4.9 mm at R36.5) | - | thin; CAD shows only a 3.3 mm hole |

## 7. Likeliest failures, ranked
1. Ring gear 2 cracks at the 0.19 mm web over a dowel groove. Certain geometry; nitrided from both sides, so probably brittle right through.
2. The four 8 mm p6/P7 pins (24-48 um interference) bulge the 50 mm journal before the RA5008 goes on. It affects assembly of every unit, and leaves lasting tension in 7075-T6.
3. RA5008 overloaded and its inner ring lifting: fs 1.45, clamp opens at about 45 N·m, M2 screws near yield.
4. Shank flange slips each time torque reverses; dowels carry. Strong enough, but expect wear and loose screws. No screw grade or torque is given for either flange.
5. Pin tilt loads one end of the stage-2 teeth, on a sun flank already past endurance stress at peak.
6. Front housing window corners: local yield at shock unless given a real radius.
7. Stage-1 pins held only 2.65 mm deep: loosening.
8. Bearing and ring seats lose their grip when hot.
9. M4 insert walls beside the bearing seat.
10. Fall on the rear rim: unresolved.

## 8. Not checked
Third mesh for the ring web; second and third meshes for press-fit contact, R0.5 window corner and main housing; planet pin by valid FE; minimum-interference contact run; full carrier with leg moment and uneven planets; thigh dowels alone; realistic fall; gear root bending and rated life; fatigue life sums; thread stripping beyond a rough look; stator fit; magnets; temperature field; ring-1 and carrier-1 by FE; plastic behaviour; dynamics behind the 2 x shock factor.
