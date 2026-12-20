# Test plan: does touch help?

Work in stages. Stop at each gate and record the result.

## Stage 1. Bench test per finger
- Stream: print the rate and the 15 values (5 chips × 3 axes).
- Noise: 60 s with no contact. Report std and drift per axis.
- Log presses: centre, four corners, shear, then a hard press.

Gate 1: rate ≥ 100 Hz, jitter < 20 %. Light touch > 10 × noise std. No clipping on a hard press (if it clips, lower the MLX90393 gain).

## Stage 2. On the gripper
1. Sweep open → closed → open with no object, 5 slow cycles. Log touch + gripper position.
2. Fit a baseline per axis against gripper position.
3. 20 block grasps and 10 pull-to-slip trials by teleop.
4. 30 min idle for temperature drift.

Gate 2: residual after baseline < 20 % of a light-grasp signal. Contact onset visible in all 20 grasps. Tare at each episode start, gripper open.

## Stage 3. LeRobot integration
- A reader thread per serial port keeps the latest sample + timestamp.
- New keys, default off: `observation.tactile.left`, `observation.tactile.right` (float32, shape 15, names `chip{0-4}_{x,y,z}`), `observation.tactile.valid`.
- Raw values in the dataset. Tare, baseline and normalisation in a processor step. Old datasets still load.

Gate 3: touch lag ≤ 1 frame at 30 fps. Control loop rate unchanged.

## Stage 4. Offline check
Train a small touch-only "object in hand" classifier on held-out episodes.

Gate 4: accuracy ≥ 90 %. If lower, stop.

## Stage 5. Policy A/B
Same data, same seed. Model A: touch on. Model B: touch zeroed. 20 trials each, alternating.
Good tasks: block pass with wrist cameras masked; grasp a paper cup without crushing it; pick from a box the head camera cannot see.

Gate 5: touch-on better by ≥ 25 points, or clearly fewer drops and re-grasps. Otherwise report "no measurable gain on this task".
