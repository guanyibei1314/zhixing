# Phase 2: attack on the analysis and on the round 4 geometry (N, mm, MPa)
Geometry: my copy of cad-3253/project, still identical to it when this was written. fea-3253/analysis.md has no section 9 yet, so round 4 exists only as log lines. Nothing in the design was changed.
Evidence labels: [FE] own CalculiX run, [HAND] own calculation (`p2hand.py`, `p2more.py`), [READ] read in a file, [ASSUMED].

## A. My run of the new carrier against the logged figures
Quarter sector, contact at pin and shoulder, friction 0.12, 13 um press, ring joined to the posts by the four dowels only. One mesh (1.1 mm at the seat); a finer run ran out of memory. Torque balance 0.6 %.
| At 280 x 1.15 = 322 N·m | FEA log | Mine | Difference |
|---|---|---|---|
| Pin tilt, even tooth load | 2.6 mrad | 2.74 mrad (1.08 at 140) | +5 % |
| Pin load going to the ring | 24 % (972 N) | 26 % (1076 N); 23 % at 140 | +11 % in force |
| Force per post dowel | 712 N | 771 N | +8 % |
| Post root, von Mises | not in the log | 247, factor 2.0 on 503 | one mesh |
Verdict: FEA's round 4 carrier result is right. CAD's 40 % ring share is wrong.

## B. The pin-tilt mismatch, old one-sided carrier, 140 N·m
| Run, same mesh, 48 um press | Tilt |
|---|---|
| Mine, friction 0.12 | 1.75 mrad |
| Mine, friction 0.001 | 3.29 mrad |
| FEA, frictionless | 2.7-3.0 (3.1 with x 1.15 at 24-48 um) |
Friction explains the whole gap. FEA blamed friction plus my coarser mesh; the mesh is not needed to explain it. Neither number was wrong: theirs is the no-grip bound, mine the gripped one. The step size also differed between my two runs (1 against 4 increments). The remaining 10-20 % between the two frictionless values is not explained.

## C. Agreed
1. One-sided carrier fails its job; four posts cure most of it.
2. Pin contact, reactions and cross-solver agreement: sound. They say themselves that this proves arithmetic, not assumptions.
3. RA5008 static factor 1.45 at 111 N·m, below THK's 2. NOT cured by round 4.
4. Lock nut: torque to preload 12.4-17.3 kN (mine 12.4-16.4), opening at 159 N·m or more, thread shear 125 (mine 124). Arithmetic right.
5. Post root gap 0.38 centred, 0.17 with the planet on its pad (mine 0.381 / 0.166).
6. Key load 844 N each if shared evenly. The keys work as an emergency lock: 282 bearing with 4 of 8 carrying.
7. New shank dowels: 5385 N each at 280, bearing 112, shear 190. Good change.
8. My 654 at the window corners came from the old dowels. Dowels gone, radii in: withdrawn.
9. Pin root 803 (theirs) against my hand 701 at the same load: theirs is better.

## D. Refuted or not supported
| Claim | Number |
|---|---|
| Ring 2 bond holds 474 N·m, factor 2.1 at 280 | That uses 12 mm of bond length. In round 4 only the 5.8 mm land fits closely. The other 6.2 mm is Ø69.0 in Ø69.2 H7: 0.20-0.23 mm gap on diameter, above the 0.15 mm the build list gives for LOCTITE 648. Land alone: 229 N·m = 1.99 at 140 and **0.99 at 280** [HAND, ENG's own strength rule] |
| End stop is the same size as shock, 280 N·m | Reflected rotor inertia 0.048 kg m2, 9.5 J at 20 rad/s. With 10-20 kN·m/rad in series [ASSUMED]: **440-620 N·m** motor off, 600-770 with the motor still pushing. The 2 x figure is plausible for landing (0 to 20 rad/s in 5 ms = 191 N·m) but not for a hard stop |
| 6706 "carries nothing in normal use" | True for the old floppy ring, not for the new stiff one. With CON's seat offset and play (13-41 um beyond play) I get **300-1800 N** against its 950 N static rating [HAND; ball size and RA5008 stiffness ASSUMED] |
| Flange test passes at 1.69 | It puts 2478 N on each pin seat. FEA gives 3156 N, mine 3052 N. The pass is for the wrong split and must be rerun |
| Stage 2 flank SH 1.16 / 1.53 / 1.23 (280 / 140 / 50) | ENG used face factors 1.12 / 1.23 / 1.56. With FEA's 1.49-1.81 / 1.34-1.73 / 1.63-1.83: **0.91-1.01 / 1.29-1.47 / 1.14-1.20** |
| Ring 2 root factor 1.45 at 280 | With the same face factors about **1.06-1.25** (scaled, exponent 0.83), below the 1.4 guide value |
| Static limit 1.5 on yield is the FKM limit | From memory FKM also asks 2.0 on ultimate; for 7075 that is 286, not 335. Post root 247 still passes; check the guideline |
Also weak: the rear housing peak (295 then 187) goes the wrong way with mesh and is not converged; aluminium fatigue limits are listed but no fatigue result is given.

## E. New faults, by consequence, with the smallest fix
1. **Hard end stop can exceed every shock margin.** Fix: leg bumper with at least 3.9 deg of linear travel at 20 rad/s with the motor cut, and a software speed limit near the stop (at 10 rad/s, 1.0 deg). Write it into the leg interface.
2. **Ring 2 bond has no margin at 280, worse when hot.** At +45 K the shell opens 19 um more than the ring; I get 1.7-3 MPa of tension in the film (ENG 5) on top of 5.3 MPa shear. Fix: raise the band between the keys from Ø69.0 to Ø69.1 (about 430 N·m, 1.9 at 280) and cure at about 65 C in a centring fixture, so it is unstressed hot. Keep the hot torque test.
3. **Shop note still says the pin's press end is p6** (build_it, step 磨外圆, parts pin1 and pin2). That brings back 24-48 um. Fix: change the note to h5.
4. **Nut may jam before it clamps.** The part's comment says the thread runs from s65.0; the model cuts it only from s65.4, with no run-out. THK's width tolerance 0/-0.12 lets the nut seat at s65.28, where its Ø49.19-49.38 bore meets a Ø49.98 journal. Fix: relief groove about Ø48.9, s64.8-65.4, after checking the bearing's bore chamfer.
5. **Nut clamp depends on friction nobody measured.** It stays closed at 111 N·m only up to friction about 0.18, after 2.3 kN bedding-in. Threadlocker applied before heating to 70 C and tightening twice may start to cure between the two. Fix: measure torque against clamp force on one sample, and put the locker on only for the final tightening.
6. **Nut has no positive lock**, under reversing tilt. Fix: one or two Ø1.5 axial pins on the thread line, bearing masked against chips.
7. **6706 fights RA5008.** Fix: remove it, or open its seat by 0.1 mm so it cannot touch.
8. **Post dowel holes are blind, 6.2 deep, for 5.9 of dowel.** A reamer's lead leaves about 1-1.5 mm undersized, so the dowel can stand 0.7-1.2 mm proud and hold the ring off. Fix: drill 8 deep; the post is 12.4 long. Flat or groove on the dowel to let adhesive out.
9. **Taking the trial ring off can pull the planet pins.** Worst case the ring grips a pin with 520 N and the pin's own seat holds 220 N. Fix: select at least 10 um at the Ø8 end, and check every shoulder is still seated.
10. **Only 0.4 mm of rim outside the M2.5 countersinks in the ring.** Fix: move those screws in to about R25.9.
11. **Planet corner 0.17 from the post root**, about 0.04 with a 0.1 tight pocket and R1.2. Fix: 0.3 x 45 deg chamfer on the planet's end corners (0.18 in the same worst case).
12. Round keys wedge: contact at 27-42 deg gives 440-755 N of radial force per key with even sharing, about double with 4 of 8. It acts only after the bond fails. No change; have the output encoder flag slip.
Post dowels, posts and the ring joint are otherwise adequate: dowel shear 61, ring bearing 88 at 771 N. The local peaks at the glued dowel-hole edge (ring 713, dowel 806) are sharp-edge values on one mesh and are not used.

## F. Reaming order
Bolting the ring, reaming the dowel holes, then boring Ø12 and Ø8 in one spindle position is the right order. Its weak points are faults 8 and 9.

## G. Not checked
Second mesh for my new carrier run; the full carrier under leg tilt with unequal planets; ring 2 bond by FE, hot, with peel; stiffness at the end stop; measured friction; RA5008 tilt stiffness; front housing by my own FE on round 4; first-stage pins at their new depth; fatigue life sums and fretting; ring 2 grinding and centring on the land; cable, magnet and winding loads; collisions between tested knee angles; anything on a real part.
