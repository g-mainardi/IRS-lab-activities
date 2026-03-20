# Project Guidelines

## Code Style
- Use Lua with ARGoS lifecycle functions: init, step, reset, destroy.
- Keep sensor and actuator logic explicit and readable; prefer small helper functions over deeply nested conditionals.
- Follow existing naming conventions used across labs and shared modules:
  - Velocity globals: left_v, right_v, MAX_VELOCITY
  - Tick counters: n_steps, MOVE_STEPS
  - Threshold constants: PROXIMITY_THRESHOLD, COLLISION_THRESHOLD, LIGHT_THRESHOLD, GROUND_THRESHOLD
- Preserve 1-indexed sensor loops (`for i=1,...`) because ARGoS Lua APIs are 1-indexed.

## Architecture
- Activity-specific controllers live under lab_activity_*/ and are selected by their matching .argos config.
- Shared reusable behavior modules live in common modules/ and are imported with dofile from controllers.
- Keep behavior layers separated:
  - Utility modules define primitive sensing/action helpers.
  - Controllers compose helpers into one policy (simple or subsumption-based).
- For subsumption controllers, preserve priority ordering where higher layers override lower-layer velocity choices.

## Build and Test
- There is no automated test suite in this workspace.
- ARGoS reference documentation (including Lua notes): https://argos-sim.info/plow2015/
- Validate behavior through ARGoS simulation runs:
  - argos3 -c hellorobot.argos
  - argos3 -c lab_activity_1/photo_taxis.argos
  - argos3 -c lab_activity_2/run-controller.argos
  - argos3 -c lab_activity_3/test-subs.argos
- Preferred on Windows: launch ARGoS inside the running container from host terminal with docker exec (instead of relying on GUI interaction):
  - docker exec -it IRS_container bash -lc "cd /root/Desktop/lab_activities && argos3 -c hellorobot.argos"
  - docker exec -it IRS_container bash -lc "cd /root/Desktop/lab_activities && argos3 -c lab_activity_1/photo_taxis.argos"
  - docker exec -it IRS_container bash -lc "cd /root/Desktop/lab_activities && argos3 -c lab_activity_2/run-controller.argos"
  - docker exec -it IRS_container bash -lc "cd /root/Desktop/lab_activities && argos3 -c lab_activity_3/test-subs.argos"
- For changes to shared modules in common modules/, rerun all implemented activity simulations (1-3).
- On Windows, run ARGoS through Docker instead of local installation. Typical container launch command:
  - docker run -it --name IRS_container -p 6080:80 -p 5900:5900 -v /dev/shm:/dev/shm -v "${PWD}:/root/Desktop/lab_activities" tjferrara/argos3:latest
- The workspace is bind-mounted into /root/Desktop/lab_activities inside the container. If needed, you can still use Real VNC Viewer and run argos3 from a terminal inside the GUI session.

## Conventions
- Prefer tuning constants near the top of each controller/module rather than hardcoding values inline.
- Maintain LED signaling patterns used for observability (e.g., collision and halt state colors).
- Keep step-time behavior deterministic unless randomness is intentional (e.g., random walk fallback).
- When adding new labs (lab_activity_4 to lab_activity_6), mirror existing structure:
  - one .argos launcher per activity
  - one primary controller script
  - shared logic factored into common modules/ when reusable

## Pitfalls
- dofile path resolution is relative to ARGoS execution context. Keep module loading compatible with running from workspace root.
- Shared globals can be overwritten across dofile-loaded modules; avoid accidental constant redefinition.
- Sensor IDs and ranges are easy to misuse; preserve the project’s front/left/right index assumptions in helper functions.
- If simulation commands fail on host Windows, verify the container is running, the bind mount points to the workspace, and commands are being executed from inside the container environment.
