# ARGoS Configuration Variations Summary

This document summarizes the differences between the main `run-controller.argos` file and its variations in `lab_activity_2`.

## Common Changes

All of the variation files include some common clean-ups compared to the original:

* They remove the invalid `target="fb1"` attribute from the `<lua_controller>` tag.
* They fix a bug where a second robot (`<foot-bot id="fb2">`) was erroneously defined inside a `<distribute>` block that had `quantity="1"`.
* They flatten some XML tags (putting them on a single line) which makes their file size slightly smaller.

## Specific File Changes

| File Name | Specific Changes vs. `run-controller.argos` | Purpose |
| :--- | :--- | :--- |
| `run-controller_light_variations.argos` | **Light Parameters changed:**<br>• `position` Z-axis changed from `0.5` to `0.8`<br>• `intensity` changed from `2` to `4` | To test the robot's light-seeking behavior with a light source that is placed higher and is brighter. |
| `run-controller_multi_robot.argos` | **Robot Distribution changed:**<br>• `quantity` increased from `1` to `5`<br>• Robot `id` prefix changed from `fb1` to `fb`<br>• Distribution `max` X-axis boundary expanded from `-2` to `-1` | To test the controller in a swarm scenario with multiple robots starting in a slightly larger spawn area. |
| `run-controller_no_noise.argos` | **Sensor/Actuator Noise removed:**<br>• `noise_level` set to `"0.0"` for the `differential_steering` actuator (was `0.02`)<br>• `noise_level` set to `"0.0"` for `footbot_proximity` (was `0.02`)<br>• `noise_level` set to `"0.0"` for `footbot_light` (was `0.02`) | To test how the robot performs in an ideal, simulated environment with zero noise interference on its inputs/outputs. |
| `run-controller_walls.argos` | **Obstacles changed:**<br>• All 3 `<distribute>` blocks generating random obstacle boxes (`o1`, `o2`, `o3`) are **removed**.<br>• Added two fixed walls (`wall1`, `wall2`) at `X=0` to create a thin door/gap in the middle of the arena. | To test the robot's obstacle avoidance and navigation through a narrow passage instead of navigating a field of random boxes. |
