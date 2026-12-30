# Structural analysis of the knee actuator (N, mm, MPa; s = distance from the rear cover face)
Status: calculated only, nothing built or measured. Geometry: rounds 0 and 3 (save 1798490316-8aa3); the final table is in section 11 (round 5); section 9 is round 4.
Tools: hand calculations (`hand.py`); the page's own solver (saved tests); an own C3D10 solver with active-set contact (`pfe.py`, `lin.py`, `ring3d.py`, `house.py`, `rear2.py`); CalculiX 2.21 on the same C3D10 meshes (`run/`). STEP parts exported from the model and meshed with gmsh.

## 1. Assumptions
| Assumption | Source | If it is wrong |
|---|---|---|
| Peak 140 N·m, both ways, thousands of times | requirement; load-list 1 | linear |
| Shock and end stop 2 x = 280 N·m | ASSUMED (load-list 4, 6). Rotor inertia through 30.6:1 decides it; nobody has simulated the landing | every shock margin scales with it. This is the most important unproven number |
| Worst planet carries 1.15 x the mean | AGMA 6123-C16 errata table, 4 planets, application level 3 (read as a web summary); level 2 gives 1.25 | 1.25 adds 9 % to pins, seats and ring roots |
| Leg: 1000 N across, 150 N along, 60 + 45 N·m tipping at the same time as the torque | load-list 3; offsets ASSUMED | sets the output bearing, its clamp and the lip. The reviewer adds 5.6 N·m for the bearing's own offset (111 N·m); accepted |
| Fall 5 kN on the rear rim | load-list 5, ASSUMED | linear |
| Bolted faces give no torque by friction in the carrier model; dowels take all | conservative; hand: 8 M4 8.8 slip at 38-56 N·m on r17 (mu 0.10-0.15), 12.9 at 65-97 | dowel and dowel-hole stress falls |
| Pin and dowel contact frictionless | conservative for the seat | small |
| 7075-T6 yield 503, ultimate 572 | makeitfrom.com gives 510/580 for T6511, Wikipedia 430-480 minimum: thick bar will be lower | with 450 every aluminium static margin drops 11 % |
| 7075-T6 fatigue 159-180 at 5e8 reversed, unnotched | makeitfrom.com 180; reviewer's source 159 | anodising lowers it further (reviewer's source: 275 to 180 at 1e7) |
| Housing at 65 °C, no loss of 7075 strength taken | not sourced: I found no readable table at 65-100 °C | a few percent |
| 100Cr6 pins yield 1700; 18CrNiMo7-6 core about 1000 | design file; from memory | see stage 1 pins |

### Limits, set before solving
| Check | Limit | Source |
|---|---|---|
| Yield, static at 280 N·m and fall | 1.5 on nominal or converged stress | FKM guideline: maximum basic factor j_p 1.5 for high consequence and high probability, as quoted in a PTC application note citing FKM table 3.5.1 |
| Local plastic strain at a contact edge | 2.2 % at 1.5 x load (5 % scaled by elongation 5.6/12.5) | FKM critical strain rule, FROM MEMORY; check in the guideline |
| Output bearing static factor | 2; 5 with impact | THK selection page (reviewer's source) |
| Clamped joints | stay closed at the worst use load, minimum preload = max / 1.6 | VDI 2230 method, as in calc-3253/mech.py |
| Mesh | change under 5 % between the last two meshes, GCI after Celik et al. (factor 1.25) | ASME J. Fluids Eng. procedure (web copy) |
| Peak at a sharp corner or contact edge | never used as a stress; radius, plastic strain or nominal stress instead | practice |

## 2. Load path, 280 N·m (140 N·m: half)
Torque: shank -> 4 dowels Ø5 at r12, 5833 N each if the screws slip -> output carrier -> 4 planet pins at r19.5, 3590 N mean, 4128 N worst (two mesh forces of 1795 N) -> planets -> sun 2 (49.6 N·m) and ring 2 (230.4 N·m).
Ring 2 -> bond Ø69.2 (or 8 keys, 844 N mean each at r34.1) -> front housing -> 8 M4 and 4 dowels Ø4 at r36.5 (1918 N each if the screws slip) -> thigh.
Sun 2 -> carrier 1, 4 pins at r11.7, 1059 N mean -> ring 1 (40.4 N·m) and sun 1 (9.2 N·m) -> housing web and stator -> 8 M2.5 case screws -> front housing.
Closed: 49.6 + 230.4 = 280; 40.4 + 9.2 = 49.6; the front housing receives 230.4 + 49.6 and hands 280 to the thigh.
Leg load: flange -> clamp ring and carrier shoulder -> RA5008 inner ring -> rollers -> outer ring -> front lip (s65.4) on one side, spacer and ring 2 on the other -> thigh face. It never passes the planets unless the carrier tilts.
Important: the rear support ring of the one-sided carrier is fixed only to the pin ends. Its bearing 6706 takes no torque, so the ring turns with the pins and gives them no side support. Each pin is a cantilever.

## 3. Contact conditions
| Interface | Model | Why |
|---|---|---|
| Pin Ø8 in carrier | contact with 12 um interference, no friction | h5/P7 is 3-24 um after CON FIX 1 |
| Pin shoulder on carrier | contact, starts just touching | nothing clamps it |
| Pin Ø12 in support ring | bonded | press fit, low load |
| Dowels in flange | contact | slides under load |
| Flange face | held in s only (screws clamp), free to slide | the saved flange test held the whole face, which hides slip, dowel load and bending |
| Ring 2 in front housing | (a) bonded film, (b) no bond, keys with 0.05 play and 0.025 radial gap | normal and failed state |
| Front housing | held at the 8 thigh inserts only | worst case for bending |
| Rear housing | case joint closed (checked by hand: 1406 N per screw against 1829 N minimum preload) | |
| Saved pin test | neck surface held rigidly | WRONG support: its 792 MPa (factor 2.14) is a clamp-edge singularity, 2269 -> 2936 MPa when refined. Not usable |

## 4. Hand checks at 280 N·m (before the finite elements)
Pin neck Ø8/Ø4, cantilever 6.65 mm: 507 bending x Kt about 1.6 = 810. Seat edge in aluminium, linear pressure: 576 (one-sided). Output dowels: 297 shear, 146 mean bearing. Ring 2 tooth root ISO style at 140: Ft/(b m) 108 x YF YS about 2.1 = 225. Ring 1 likewise 79 x 2.1-2.3 = 165-180. Front housing 2.2 mm wall as a plain tube 13.5, rib bending 60. Shank face under 105 N·m tilt: 37 MPa preload against 16: stays closed. Housing barrel as a beam under 5 kN: 14.

## 5. Mesh convergence and solver agreement
| Item | Meshes (size: value) | Verdict |
|---|---|---|
| Pin root R0.8, clamp far away, 3590 N, mises | 0.30: 768; 0.20: 800; 0.135: 797; 0.09: 803 | converged, GCI 2.2 % |
| One-sided pin: position of planet 2, 4128 N | 0.85: 0.144; 0.60: 0.149; 0.42: 0.149 mm | converged 0.1 % |
| Seat mouth, elastic | 0.85: 1317; 0.60: 1601; 0.42: 1824 | singular contact edge; elastic value not used, plastic run instead |
| Seat, 0.25 mm under the wall | 796 / 846 / 753 | +-6 % |
| Ring 2 root at 140, stiff bore | 0.10: 260; 0.07: 257; 0.05: 256; twice the layers 254 | converged 2 % |
| Ring 1 root at 140 | 0.10: 186; 0.07: 183 | converged 2 % |
| Front housing, window band, 280 + leg | 0.8: 168; 0.5: 140; coarse 139 | 139-168 at sharp window corners |
| Front housing, slot floor corner, 4 of 8 keys | 0.8: 302; 0.5: 354; 0.33: 403 | SINGULAR: square slot floor. Needs a radius |
| Front housing, lip corner, 280 + leg | 0.7: 113; 0.45: 162; 0.3: 168 | sharp corner, slow growth; hand nominal 131 |
| Rear housing, 5 kN fall, with stator and bulkhead | 1.1: 295; 0.8: 187 | at the stator edge, not converged; shell elsewhere under 95 |
Same mesh, own solver against CalculiX: carrier sector with contact (closed set handed over) 1601/1602, 846/846, 148/148; front housing 139.0/139.0; rear housing 951/951. So the two solvers agree; that proves the arithmetic, not the assumptions. Reactions equal the applied loads to 0.1 % in every run (80.47 N·m per sector, 280.00 N·m, 1000/150 N, 5000 N).

## 6. Results on round 0-3 geometry
1. **One-sided planet carrier fails its job.** Pin tilt 7.5 mrad at 280 N·m = 79 um over the 10.5 mm tooth face with an even load. Coupled with tooth stiffness (`khb.py`, 14-20 N/mm/um per mesh, assumed) the tilt settles at 47-50 um and the face load factor is KHb 2.2-3.1 at 140-280 N·m, 1.95-3.1 at 50 N·m. The calculation sheets used far less. Plastic strain at the seat: 1.3 % at 280 N·m x 1.15, 3.9 % at 1.5 x that: above the 2.2 % limit.
2. **Two-sided carrier (FIX 1), trial geometry:** tilt 17 um (posts fully joined) to 26 um (joined by a dowel only), KHb 1.5-1.95, plastic strain 0.9 % and 2.1 % at 1.5 x: just inside. Worst point moves to the Ø5 dowel holes at the flange.
3. Ring 2 bonded: root 225 at 140 N·m with an elastic aluminium shell behind it (254-260 in a rigid bore). ENG's 2D value is 199 because its tangential support is soft. Rated with the same K 1.44: SF 1.64 -> 1.45 at 280 N·m (31CrMoV9). With KHb from a tilted pin the factor falls further.
4. Ring 2 on keys only (bond gone), 4 of 8 keys carrying, 280 N·m: tooth root beside a key 873, key root 1025 at the sharp end of the key band: yields locally. The keys are an emergency lock, not a second load path.
5. Ring 1 in 3D: root 183, rim outside 103 at 140 N·m. ENG had root 76 and rim 216: the flange supports the barrel, and the hand value (165-180) backs 183. Governing stress falls from 216 to 183, so SF rises from 1.34 to about 1.58 at 280 N·m.
6. Counterbore walls of 1.3 mm in the front housing: 93-133 at 280 N·m with leg load, factor above 3.
7. Pin root 803 at 3590 N, 924 at the worst planet: factor 1.84 on 1700.

## 7. Open questions answered
- **CON FIX 9 (2 instead of 4 Ø2 dowels in ring 1):** yes. 860 N each at 280 N·m: shear 274, bearing in the 2.2 mm web 195 = factor 2.6 on yield.
- **6706:** it carries nothing in normal use. To touch, the carrier must move 15-40 um at s39.4, i.e. tilt 0.7-1.8 mrad about RA5008; RA5008's tilt stiffness is not published in anything I could open, so this is a judgement, not a proof. It adds no strength that I can count. Removing it does not change any margin here; keep or drop is a design choice. It does not cure RA5008's low static factor (1.45-1.51); a second support outside the actuator does.
- **Clamp ring screws under tilt:** they do separate. Keeping the inner ring closed needs 4M/D: 4.1 kN at 55 N·m, 7.9 kN at 105 and 8.4 kN at 111, plus 150 N. Eight M2 give at least 3.9 kN (8.8) or 5.7 kN (10.9), before settling and before the 38 % lost to rocking. Needed: 10 kN installed, all of it on the inner ring. 16 M2 of 10.9 (17/37/53/73 deg + 90 k) give 11.5 kN if rocking is removed. A retaining compound on the Ø50 journal could carry about 110 N·m by itself at 7 N/mm2 (ENG's derating), so it is a useful second line.
- **Ring rims and counterbore walls:** answered in section 6, items 3-6.

## 8. The blind review, item by item (redteam-3253/blind.md, old geometry)
| Blind result | Mine | Answer |
|---|---|---|
| 1. Ring 2 web over a dowel groove cracks (1034 at 2.5 x) | hand and ENG's 2D agree | ACCEPTED; grooves are gone |
| 2. Stacked press fits, 24-48 um, bulge the journal 16-32 um | hand: about 350 hoop (CON); I modelled 12 um | ACCEPTED; pins now h5, 3-24 um. Bulge then 2-16 um by the reviewer's scaling: grind Ø50 after pressing the pins (VER FIX 14) |
| 3a. RA5008 static factor 1.45 at 111 N·m | 1.51 at 105 N·m; with 111: P0 = 1000 + 0.44 x 150 + 2 x 111000/57 = 4961, 1.45 | ACCEPTED, 4 % apart by load only. Fails THK's 2. Not curable inside this size |
| 3b. Inner ring lifts at 45 N·m, 0.41 of 111 | need 8.4 + 0.15 kN; 8 x 690 N x 0.62 reaching the ring = 3.4 kN = 45 N·m | ACCEPTED and confirmed by a separate route |
| 4. Shank flange slips (55-83 N·m) | 38-56 (8.8) or 65-97 (12.9) on r17, at minimum preload | ACCEPTED; theirs uses r18 and mean preload. Dowels must carry the torque and be fitted without play |
| 5. Pin tilt 1.60-1.75 mrad at 140, 4.67 at 2.5 x (350 N·m equivalent) | 3.76 mrad at 140 x 1.15, i.e. 3.27 at 140 even | DISPUTED IN SIZE, agreed in kind. Mine is twice theirs: their pin and seat start with 48 um interference and friction 0.12, which grip the neck over its whole length; mine has 12 um or none and no friction. With the new 3-24 um fit mine is the right side to stand on, but the truth lies between 1.7 and 3.3 |
| 5b. Sun flank past endurance at peak (1790 against 1500) | not mine to rate; KHb from section 6 makes it worse | ACCEPTED, for ENG |
| 6. Window corners 654 at R0.5, 280 + leg | 139-182 with the ring bonded (even load), sharp corners | DIFFERENT LOAD: theirs comes from 4 dowels of 1000 N (x 2) in the old grooves pushing a window edge. Bond intact, the load is spread. With the bond gone and 4 keys carrying, mine reaches 367 at the slot. Recheck with R1.6 on round 4 |
| 7. Stage 1 pins 2.65 mm deep: bending 769, edge 1532 at 2.5 x | 708 and 1410 at 2.3 x; scaled to 2.5 x 770 and 1533 | ACCEPTED, equal. Rigid-plastic capacity of the socket is 1.14 x the shock load for 1000 MPa core strength, 1.71 for a 1500 MPa case. Below 1.5 on the core: FAILS. FIX 2 below |
| 8. Seats lose grip at +60 K | same expansion figures | ACCEPTED; journal ground for it, ring 2 bonded, needs a hot torque test |
| 9. Insert wall 1.05 mm beside the bearing seat | 3D run with Ø4.9 holes: under 133 | ACCEPTED as thin, stress is low; fit inserts before finish boring |
| 10. Fall: 1922 on a bare edge | bare shell 951-1108; with stator and bulkhead 187-295 at the stator edge, 95 elsewhere | RESOLVED enough: factor at least 1.7, but the peak is not converged |
| Lip 112-123 | 113-168 | mine adds the full couple on the lip side; both far below yield |
| Pin neck 876 (hand, 2.5 x) | FE 803 at 2 x, scaled 1004 | 13 % lower: Kt is 1.7 by FE, not 1.6, and their lever is shorter |

## 9. Final check on the built geometry (hash a7e3dda978746585: round 4 + FIX 4)
Loads as in section 1. "280 x 1.15" means every pin carries the worst planet's load, which is 322 N·m in total: right for pins, seats and posts, 15 % too high for the shank dowels (corrected in the table).

**Models and balance.** Carrier sector with pin, support ring, Ø4 post dowel, M2.5 post screw (850 N), 8 mm aluminium shank plate, Ø6 dowels and M4 screws at 4.4 kN each, all in frictionless contact, 12 um pin interference (`lin4.py`). Applied 80.5 N·m per sector, reaction 80.3-80.4. Front housing: 280.00 N·m, 1045 N, 157.5 N applied and returned exactly (`house.py`).

**Convergence**
| Quantity | 0.70 | 0.50 | 0.36 mm | Verdict |
|---|---|---|---|---|
| Pin load share of the ring, even load | 28 % | 28 % | 28 % | converged |
| Force per post dowel, even load | 845 | 861 | 861 N | converged |
| Pin tilt, 4128 N, even load | 2.76 | 2.63 | 2.83 mrad | +-4 % |
| Post root R1, largest tension | 186 | 190 | 190 | converged |
| Post dowel hole, 0.7 mm inside | 218 | 226 | 223 | converged |
| Shank dowel hole, 1 mm inside, elastic | 800 | 854 | 870 | above yield: plastic run used |
| Front housing, window band, 280 N·m + 111 N·m tilt | 70 (1.6) | 70 (1.25) | | converged |
| Front housing, slot floor R0.5, bond failed, 4 of 8 keys | 293 (0.5) | 314 (0.35) | | 7 % apart, two meshes only |

**Pin share.** The even-load share is 28 %; with the load where the tilted teeth put it (1.5 mm toward the flange) the ring takes 24 % (972 N) and the Ø8 seat 76 % (3156 N); 712 N per post dowel. The 40 % used in the saved flange test is wrong in both directions: posts tested too hard, seats too gently. Neither the 1.7 nor the 1.39 is the right margin; the elastic-plastic run below replaces both.

**Tilt and face load factor.** 10 um over the face at 140 N·m, 20 um at 280 (drawn one-sided: 50 after load shift). KHb 1.7 at 50, 1.5 at 140, 1.65 at 280 N·m; range 1.44-1.99 for tooth stiffness 14-20 N/mm/um (assumed) and 0-4 um crown. One-sided: 2.0-3.1.

**Elastic-plastic run** (dowels carrying everything, no friction). Plastic strain at the shank dowel holes against torque through the dowels: 0.7 % at 209, 1.4 % at 258, 2.2 % at 322, 3.6 % at 419, 4.8 % at 483 N·m. At 483 N·m the pin seat has 0.45 % and the posts none.
Screw friction (mu 0.10-0.15, minimum preload): 65-97 N·m with 12.9 screws, 38-56 with 8.8. So the 2.2 % limit is reached at 387-419 N·m (12.9) or 360-378 (8.8).

**6706, by hand.** Now that the ring is stiff, a seat offset beyond the bearing's own play goes straight into the balls. Palmgren's point-contact formula with an ASSUMED 22 balls of 2.2 mm: 13 um excess (rms offset 28, play 15) gives about 1.0 kN; the worst case (offset 44, play 2.5) gives about 6 kN with rigid seats. Its static rating is 0.95 kN. It adds no strength that any margin here relies on. **Remove it** (about 20 g lighter), or open its seat so that it never touches.

**Lock nut, by hand.** The inner ring stays closed while F > 2M/r = 2 x 111/0.0257 = 8.64 kN, plus 0.16 kN axial. Least clamp force 12.4 kN (110 N·m, mu 0.16) less 2.3 kN bedding = 10.1 kN: closed up to 128 N·m, 1.15 on 111. With mu 0.20 (dry anodised threads, T/F about 11) only 7.7 kN is left and it opens at 97 N·m. So the margin is the friction: measure T/F on a sample, or tighten by angle.

### Final table
Condition: a leg bumper and a speed limit keep the end stop from exceeding 280 N·m. A bare hard stop gives about 440-620 N·m (section 10) and voids every shock margin below.
Numbers in MPa unless given. "Built-in" is the page's own solver. A pass is an estimated pass.
| Part | Load case | Limit (source) | Hand | Built-in | FE converged (own solver; CalculiX where marked C) | Margin | Verdict |
|---|---|---|---|---|---|---|---|
| Pin Ø8 root R0.8 | 280 x 1.15, two-sided | 1700 yield / 1.5 (FKM) | 810 as cantilever | 792 at a rigid clamp: not usable | 803 at 3590 N, GCI 2 % (C); 924 at the worst load as a cantilever, less now | at least 1.84 | pass |
| Pin seat in carrier, 7075 | same x 1.5 | 2.2 % plastic strain (FKM, from memory) | edge 576 | not usable, share wrong | 0.45 % at 1.5 x | over 1.5 | pass |
| Posts, roots R1 | 280 x 1.15 | 503 / 1.5 | 150 | 1.69 x with the wrong share | 168 v. Mises (C: 150 against 142 at the shifted load) | 3.0 | pass |
| Post dowel Ø4 and its hole | same | 503 / 1.5 | shear 57, bearing 29 | | 226 at 0.7 mm inside | 2.2 | pass |
| **Shank dowel holes 4 x Ø6** | 280, no planet factor | 1.5 on torque to 2.2 % strain | mean bearing 112 | hidden by the rigid clamp | 2.2 % at 322 N·m through the dowels | 1.38-1.50 with 12.9 screws, 1.29-1.35 with 8.8 | **just short** |
| Shank screws 8 x M4 | 140 | no slip (VDI 2230) | 65-97 N·m (12.9) | | | 0.5-0.7 | slips; dowels are compulsory |
| Tooth face, stage 2 | 140 / 280 | none of its own; goes to the gear rating | | | KHb 1.5 / 1.65 (mesh-converged tilt) | | for ENG |
| Ring 2 bond itself | 140 / 280 | 1 on ENG's derated strength | 1.99 / 0.99, front land only (reviewer) | | not run | 0.99 at 280 | **no margin at shock** |
| Ring 2 tooth root, bonded | 140 | ENG's rating, guide 1.4 | 225 | | 225 with elastic housing, 254-260 rigid, 2 % | with K 1.44: 1.45 at 280 | **1.06-1.25 with the new KHb** (reviewer's scaling): below the 1.4 guide |
| **Ring 2, bond failed** | 280, 8 keys, 0.05 play | no crack; about 800 core yield (assumed) | key bearing 110-150 | | root 570; key root 911 at a sharp end; keys share 1218 / 492 N, one mesh | below 1 at the key end | **emergency lock only** |
| **Ring 2, bond failed, 4 of 8 keys** | 280 / 140 | same | | | root 873 / 489, key root 1025 / 553 (140: two meshes, 7 %) | below 1 / 1.45 | **holds 140, not proven at 280** |
| Ring 1 root / rim | 140 | ENG's rating | 165-180 | | 183 / 103, 2 % | about 1.58 at 280 | pass |
| Front housing, bonded | 280 + 1000 N + 111 N·m tilt | 503 / 1.5 | rib 60, lip 131 | 3.58 (estimate) | windows 70; lip corner 134; counterbore wall 125 (C on round 3: identical) | 3.7 | pass |
| Front housing slot floors R0.5 | 280, bond failed, 4 of 8 keys | 503 / 1.5 | | | 314, two meshes, 7 % apart | 1.6 on yield | borderline pass; the 185,000-node third mesh did not finish |
| Inner ring lock nut M50 x 0.75 | 111 N·m tilt | stays closed (VDI 2230) | 10.1 kN against 8.8 | | not run | 1.15 | pass if mu is 0.12-0.16 |
| **RA5008C** | landing 111 N·m, no outer support | static factor 2; 5 with impact (THK) | 1.45; 5.7 with outer support | | | 0.73; 1.1 with it | **fails alone**; outer support is compulsory |
| **6706** | seat offset | C0 0.95 kN | 1.0-6 kN | | | 0.2-0.9 | **remove or open the seat** |
| Stage 1 pin socket, 3.45 mm deep | 280 x 1.15 | 1.5 on rigid-plastic capacity, core 1000 | 1.78; bending 708 | | not run | 1.78 | pass |
| Ring 1 dowels, 2 x Ø2 | 280 | 503 / 1.5 bearing | 195 | | not run | 2.6 | pass |
| Rear housing | 5 kN fall | 503 / 1.5 | 14 as a beam | | 95 in the shell; 187-295 at the stator edge (bare shell C: 951) | 1.7 | pass, peak not converged |

### Not checked
Fatigue life (no material curve at a readable source; 50-140 N·m walking and squat cycles are open); uneven sharing between the shank dowels; leg tilt acting on the carrier together with torque (hand: journal bending 9 MPa); RA5008 tilt stiffness and life; the bond itself and all fits at 65-100 °C; the shock factor of 2; the lock nut thread and its loosening; round 4 seats, posts and dowels under repeated yielding; stator bond; sun and planet roots by FE.

## 10. Answer to the second review (redteam-3253/phase2.md)
**CalculiX on the round 4 carrier** (same mesh and closed set, load 1.5 mm toward the flange): post root 150 against 142, pin root 741 / 783, shank hole 799 / 800, post dowel hole 191 / 182, pin displacement 180 / 178 um. Within 6 %; the rest comes from the small stabilising springs, which differ. It checks the elastic state; the elastic-plastic run was not repeated in CalculiX.

**6706: it can go, but only together with the outer support of the shank.** RA5008 tilt stiffness is an ESTIMATE: Palmgren line contact, 15 of 30 rollers of 4 mm effective length per direction (assumed), doubled for the rings.
| | Outer support (500 N, 150 N, 20 N·m left, assumed split) | None, landing (111 N·m) | None, walking (55 N·m) |
|---|---|---|---|
| RA5008 load P0 / static factor | 1268 N / 5.7 (THK asks 5 with impact) | 4961 N / **1.45** | 2430 N / 3.0 |
| Tilt | 0.2 mrad | 0.95 mrad | 0.5 mrad |
| Extra lead error over the tooth face | 2 um | 10 um | 5 um |
| KHb with it, 50 / 140 / 280 N·m | 1.68 / 1.59 / 1.72 | - / 2.05 / 1.98 | 1.83 |
| Sideways shift of the output encoder disc | 10 um | 48 um | 25 um |
The shift is small against the 1.5 mm gap and the 0.75 mm radial room around the shaft; its effect on the angle was not checked against the datasheet. Without the outer support the bearing fails its own factor, and a 6706 would not save it: it would take 300-1800 N from seat offset alone (reviewer), 1.0-6 kN by my stiffer estimate, against 950 N.

| Reviewer's point | Answer |
|---|---|
| Friction explains the tilt gap | ACCEPTED. I had blamed mesh too. True value lies between 1.75 and 3.0 mrad at 140 N·m on the old carrier |
| Ring 2 bond: only the 5.8 mm land counts, 229 N·m, 0.99 at 280 | ACCEPTED: 0.20-0.23 mm on the rear band is outside the adhesive's range. My bonded model assumed both bands. So at shock the keys may have to work, and they are only proven to 140 |
| Hard stop 440-620 N·m | ACCEPTED: 9.5 J into a stiff train. Every 280 N·m margin here holds for landing shock only. A leg bumper and a speed limit near the stop are conditions of this table |
| Flank 0.91-1.01 at 280; ring 2 root 1.06-1.25 | ACCEPTED in direction; the gear rating is ENG's to finalise |
| Post root 247 | I get 142-168 on three meshes with the R1 fillet; theirs is one coarse mesh. Both pass |
| FKM also asks 2.0 on ultimate: 286 for 7075 | From memory on both sides. Against 286: post root 168, windows 70, lip 134, counterbore 125 still pass; slot floors 314 (bond failed, 4 keys) then FAIL at shock |
| Rear housing not converged; fatigue missing | ACCEPTED, listed as not checked |
| 6706 fights RA5008 | ACCEPTED: remove |
| Nut run-out, dowel depth, screw rim, planet corner, p6 note, build faults | not checked by me; I see no reason to dispute them |

## 11. Round 5, final geometry (version 1798527109-1590, hash 1a3cf88fae9e4259). REPLACES the matching rows of section 9
Changes checked: 6706 gone, support ring 4.2 mm, longer pins and dowels, windows closed, ring 2 band Ø69.1, housing ribs replaced by a full ring at the spigot. Shock limit now 210 N·m until measured; 280 is kept for comparison. Condition as before: outer shank bearing and a cushioned stop.

**1. Carrier with the thicker ring** (4128 N on every pin, 280 x 1.15)
| Even tooth load | 0.7 | 0.5 | 0.4 mm | Verdict |
|---|---|---|---|---|
| Pin tilt, mrad | 2.07 | 1.94 | 2.22 | 2.1 +-7 %; ENG's 2.12 CONFIRMED (was 2.7) |
| Ring share | 26 % | 27 % | 27 % | converged |
| Post dowel, N | 804 | 815 | 819 | converged; 684 at the real load position. CAD's 870 is on the safe side |
| Post root R1, v. Mises / tension | 137 / 157 | 137 / 156 | 139 / 158 | converged |
| Post dowel hole, 0.7 mm inside | 185 | 190 | 181 | converged |
| Ring dowel hole edge | 339 | 359 | 369 | contact edge, slow growth |
| Pin root | 748 | 783 | 798 | +2 % at the last step |
Balance 80.40 against 80.52 N·m per sector. With the load 1.3 mm toward the flange: seat 3196 N, ring 932 N (23 %), tilt 1.60 mrad, post root 122. CalculiX, same mesh and closed set: post root 126, pin root 730 against 756, seat 372 / 372, shank hole 805 / 806, displacement 174 / 173 um: within 4 %. The built-in test's 3160 N and 870 N are right enough.

**Face load factor, stage 2** (17 N/mm/um, 4 um crown; range 14-20 N/mm/um and 0-4 um; last column +-5 um helix error)
| N·m | Tilt over 10.5 mm | KHb | Range | With helix error |
|---|---|---|---|---|
| 50 | 3.2 um | **1.65** | 1.56-1.82 | 1.63-1.79 |
| 140 | 8.4 | **1.42** | 1.36-1.82 | 1.28-1.62 |
| 210 | 12.6 | **1.44** | 1.38-1.82 | 1.29-1.64 |
| 280 | 16.8 | **1.50** | 1.43-1.82 | 1.34-1.66 |
RA5008 tilt with the outer support adds about 0.04-0.08.

**2. Main housing without ribs.** With the 6706 gone no leg load passes through this part: it goes RA5008, front housing, thigh. Its torque is the 49.6 N·m reaction of ring 1 and stator at 280. So it was run with that torque, and with the 5 kN fall on top. Stator and bulkhead in place, joint face closed.
| | 111,000 nodes | 164,000 nodes |
|---|---|---|
| Web, torque + fall | 22 | 22 |
| New spigot ring, torque + fall | 4 | 3 |
| Shoulder at the case screws | 91 | 94 |
| Barrel at the stator edge | 295 | 167 (still a corner peak, not converged) |
Torque alone: web 21, CalculiX identical. Reaction 49.6 N·m and 5000 N returned. The ribs are not needed.

**3. Ring 2 with a real film and the closed 2.2 mm wall** (`ring5.py`, film 15 um at the land and 115 um at the band, shear modulus 400 ASSUMED, 100 as a check; keys left out)
- Tooth root 349 (0.10 mm) and 347 (0.075) at 210 N·m = 232 per 140 N·m (343 with the soft film). Confirms 225 +3 %.
- The two bands do NOT share by area. The stiff thin land takes about 86 % of the torque, the thick band about 14 %. ENG's 440 N·m adds both at full strength, which needs the land to yield first. On the elastic share the land reaches its 229 N·m at 266 N·m of ring torque, i.e. **1.54 at 210 and 1.16 at 280 N·m** output (2.31 at 140), against 1.9 by adding.
- Mean film shear is only 3.5, but beside each loaded tooth it is 16-29 (99 % value) with 30-52 of pull-off, against a 25 lap strength. These figures depend on the assumed film; they travel round with every planet. Whether the film survives that is a fatigue question no calculation here answers: the hot torque test must be cyclic, not one pull.
- Root safety, scaled from ENG's figures (31CrMoV9, exponent 0.83 on KHb): 50 N·m 2.5; **140 N·m 1.32 (1.18-1.44)**; 210 N·m 1.52; **280 N·m 1.10 (1.01-1.21)**; guide value 1.4. ENG to confirm.

**4. Front housing, closed windows**, 280 N·m + 111 N·m tilt + 1050 N: pocket band 37 / 39 (two meshes), lip corner 86 / 133 with refinement at the sharp corner (hand 131), counterbore wall 125. CalculiX identical on the coarse mesh (67.9 / 67.9, 33.1 / 33.1). Factor 3.8. Bond-failed key slots were not rerun; the wall there is now stiffer than in the 314 case.

### Final table, round 5
| Part | Load case | Limit (source) | Hand | Built-in | FE converged (C = CalculiX) | Margin at 210 / 280 | Verdict |
|---|---|---|---|---|---|---|---|
| Pin Ø8 root | x 1.15 | 1700 / 1.5 (FKM) | 810 cantilever | 10.5 x, says little | 798 (C 730 against 756) | 2.8 / 2.1 | pass |
| Pin seat | x 1.15 | 2.2 % strain (FKM, from memory) | | | not rerun; round 4 0.45 % at 1.5 x 280, seat load +1 % | over 1.5 | pass |
| Posts | x 1.15 | 503 / 1.5 | 150 | 2.56 x | 139 (C 126 against 122) | 4.8 / 3.6 | pass |
| Post dowel holes | x 1.15 | 503 / 1.5 | bearing 35 | | 190 | 3.5 / 2.6 | pass |
| Shank dowel holes, 12.9 screws | no planet factor | 1.5 to 2.2 % strain | bearing 112 at 280 | hidden by the clamp | round 4 run, flange unchanged | 1.84-2.0 / 1.38-1.50 | pass at 210, just short at 280 |
| Front housing | torque + leg | 503 / 1.5 | lip 131 | 4.99 estimate | 133 (C identical) | 3.8 at 280 | pass |
| Main housing | torque + 5 kN fall | 503 / 1.5 | 14 | | 94; corner 167-295 | 1.7 at the unconverged corner | pass |
| Ring 2 bond | mean strength, elastic share | 1.5 wanted (practice) | | | land carries 86 % | 1.54 / 1.16 | **pass on paper at 210 only; cyclic hot test decides** |
| Ring 2 root | KHb above | 1.4 guide (ENG) | 225 at 140 | | 232 at 140, 1 % | 1.52 / 1.10; 1.32 at 140 | **below the guide at 140 and 280** |
| Ring 2 keys, bond failed | 4 of 8 | no crack | | | round 3 run, ring unchanged there | proven to 140 | emergency only |
| RA5008C, outer support | 1000 N leg | 2; 5 with impact (THK) | 5.7, assumed split | | | 5.7; 1.45 without | pass only with the support |
| Lock nut | 111 N·m | closed (VDI 2230) | 1.15 | | not run | 1.15 | pass if mu 0.12-0.16 |
Ring 1, stage 1 pins, ring 1 dowels: unchanged from section 9. Not checked: as section 9, plus the bond under cyclic load and the lock-pin half holes.
