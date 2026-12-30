# Loads: humanoid knee joint actuator (140 N·m peak, Ø80 × 67 mm, 48 V, ~20 rad/s)
Owner: a robotics team building a CNC prototype. Housing bolts to the thigh, output flange to the shank.
Robot mass is not given. ASSUMED about 35 kg (G1 class), thigh and shank about 0.3 m each. All figures are peaks with no safety factor.

1. Full effort (USE). Motor drives the output at the stated 140 N·m, either direction, at any angle; e.g. a deep squat, stair or jump push-off. Lands on output flange and its bolts/pins, second-stage carrier, planets, sun and ring, ring-to-housing joint, and the housing mounting bolts, which carry the equal reaction. The structure holds housing and flange. Acts with load 3. Lasts seconds at most, and comes thousands of times. Gears see it as repeated bending: count both flanks, since torque reverses.

2. Everyday walking and standing (USE). About 30 to 50 N·m, swinging and partly reversing, about once a second, with small oscillations when standing. Lands on the same path, and on bearing raceways over a small arc. Comes millions of times, so it sets gear pitting, bearing life, screw loosening and fretting. Continuous heating comes from here.

3. Leg force through the joint (USE). In running or landing, ground force peaks at about 3 × body weight: about 1000 N across the axis. The leg is offset from the flange, so it also tips the output: with about 60 mm offset (assumed), 60 N·m. A sideways foot load of about 150 N at 0.3 m adds 45 N·m of tipping and 150 N along the axis. Lands on the output bearing, flange, front cover and its screws. Both ways along and across the axis. Acts with load 1. Thousands of times; the walking share, about 500 N, millions of times.

4. Landing shock and backdriving (USE). A jump or stumble forces the knee to bend faster than the controller reacts. Rotor inertia, multiplied by the ratio squared, resists, so the teeth see more than the motor makes. Estimate about 1.5 to 2 × the peak: 210 to 280 N·m for a few milliseconds. No part slips first, unless the maker adds one. Lands on both gear stages, the sun-to-rotor joint and the flange joint. Hundreds of times.

5. Fall of the robot (MISHAP; INJURY if the knee lets go under a robot near people). 35 kg topples from standing, about 0.6 m drop of the middle, on hard floor. The knee is a likely first contact: estimate 3 to 5 kN for a few milliseconds on the outer rim of the housing, back cover or connectors, from outside or front. Structure on the leg takes part of it. Occasional, tens of times in a prototype's life.

6. Run into the end stop (USE). Software fault or a hard kick drives the joint into its hard stop at up to 20 rad/s with full torque. The stop belongs to the leg, not the actuator. Rotor energy goes through the gears: same size as load 4, about 280 N·m, single direction each time. Occasional.

7. Trapped finger or limb (INJURY). The knee closes on a person at up to 140 N·m: about 450 N at 0.3 m. The breakage is not what hurts; losing control is. An overvoltage, encoder or bus failure must not leave torque on. Lands on the controller, encoders and brake-free backdriving. Any time.

8. Cable tug (USE). Someone pulls or snags the power or CAN lead: about 50 N, any direction, on each connector, its board pads and the back cover. Hundreds of times; higher pulls should unplug it first.

9. Heat and spin (USE). Copper loss at peak warms the winding within seconds; the magnets are pulled outward or off the rotor at top motor speed (output speed × ratio, roughly 4000 to 5000 rpm) while hot. Lands on the magnet bond or sleeve, stator press fit and board. Heat stays for minutes in continuous work, and the housing can get hot enough to burn a hand (a touch-temperature limit applies, ISO 13732-1).

10. Assembly by hand (USE). Pressing bearings and stator: a bench press gives several kN. It must go through the ring being fitted, never the balls or rollers. The rotor snaps into the stator with roughly 100 to 200 N of magnet pull (assumed), and can pinch fingers. Every time it is serviced.
