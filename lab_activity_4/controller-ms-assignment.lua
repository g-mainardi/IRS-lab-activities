local vector = require("vector")

-- Motor schemas assignment (Lab 4):
-- 1) Attractive schema towards light.
-- 2) Repulsive schema away from obstacles.
-- 3) Small exploratory schema to avoid local minima.
-- The final vector is converted into wheel speeds.

MAX_VELOCITY = 15
MOVE_STEPS = 12

PROXIMITY_THRESHOLD = 0.8
COLLISION_THRESHOLD = 1.0
LIGHT_THRESHOLD = 0.02
LIGHT_REACHED_THRESHOLD = 0.95
GROUND_THRESHOLD = 0.2

K_LIGHT = 9.0
K_OBSTACLE = 22.0
K_WANDER = 0.25
K_TRANSLATIONAL = 0.80
K_ANGULAR = 2.20
MAX_ANGULAR = 8.0
MIN_FORWARD_SPEED = 1.0

left_v = 0
right_v = 0
n_steps = 0
WHEEL_AXIS_LENGTH = 0

wander_vector = {length = K_WANDER, angle = 0.0}

function clamp(value, min_value, max_value)
    if value < min_value then
        return min_value
    elseif value > max_value then
        return max_value
    end
    return value
end

function normalize_angle(angle)
    local two_pi = 2 * math.pi
    while angle > math.pi do
        angle = angle - two_pi
    end
    while angle < -math.pi do
        angle = angle + two_pi
    end
    return angle
end

-- Return the strongest light reading and its sensor id.
function get_max_light()
    local best = {id = 1, value = 0}
    for i = 1, #robot.light do
        if robot.light[i].value > best.value then
            best.id = i
            best.value = robot.light[i].value
        end
    end
    return best
end

-- Return the strongest proximity reading.
function get_max_proximity()
    local max_value = 0
    for i = 1, #robot.proximity do
        if robot.proximity[i].value > max_value then
            max_value = robot.proximity[i].value
        end
    end
    return max_value
end

-- Halt condition: all ground sensors are on the dark spot.
function is_on_black_spot()
    for i = 1, 4 do
        if robot.motor_ground[i].value >= GROUND_THRESHOLD then
            return false
        end
    end
    return true
end

-- Attractive force generated from light sensor readings.
function schema_phototaxis()
    local v = {length = 0.0, angle = 0.0}

    for i = 1, #robot.light do
        local reading = robot.light[i]
        if reading.value > LIGHT_THRESHOLD then
            local contribution = {
                length = K_LIGHT * reading.value,
                angle = reading.angle
            }
            v = vector.vec2_polar_sum(v, contribution)
        end
    end

    return v
end

-- Repulsive force generated opposite to obstacles.
function schema_obstacle_avoidance()
    local v = {length = 0.0, angle = 0.0}

    for i = 1, #robot.proximity do
        local reading = robot.proximity[i]
        if reading.value > 0.01 then
            local contribution = {
                length = K_OBSTACLE * reading.value * reading.value,
                angle = normalize_angle(reading.angle + math.pi)
            }
            v = vector.vec2_polar_sum(v, contribution)
        end
    end

    return v
end

-- Small random vector to break deadlocks and symmetries.
function schema_wander()
    if n_steps % MOVE_STEPS == 0 then
        wander_vector = {
            length = K_WANDER,
            angle = robot.random.uniform(-math.pi, math.pi)
        }
    end
    return wander_vector
end

-- Convert polar resultant vector to differential wheel speeds.
function vector_to_wheels(resultant)
    local heading = normalize_angle(resultant.angle)
    local v = K_TRANSLATIONAL * resultant.length

    if math.abs(heading) > math.pi / 2 then
        v = v * 0.25
    end

    v = clamp(math.max(v, MIN_FORWARD_SPEED), 0, MAX_VELOCITY)
    local w = clamp(K_ANGULAR * heading, -MAX_ANGULAR, MAX_ANGULAR)

    local vl = v - (WHEEL_AXIS_LENGTH * w) / 2
    local vr = v + (WHEEL_AXIS_LENGTH * w) / 2

    return clamp(vl, 0, MAX_VELOCITY), clamp(vr, 0, MAX_VELOCITY)
end

function set_status_leds(max_prox)
    if max_prox >= COLLISION_THRESHOLD then
        robot.leds.set_all_colors("red")
    elseif max_prox >= PROXIMITY_THRESHOLD then
        robot.leds.set_all_colors("orange")
    else
        robot.leds.set_all_colors("black")
    end
end

function init()
    WHEEL_AXIS_LENGTH = robot.wheels.axis_length
    left_v = 0
    right_v = 0
    n_steps = 0
    first_reach_step = -1
    collision_ticks = 0
    robot.leds.set_all_colors("black")
end

function step()
    n_steps = n_steps + 1

    local max_light = get_max_light()
    local max_prox = get_max_proximity()

    if first_reach_step == -1 and (is_on_black_spot() or max_light.value >= LIGHT_REACHED_THRESHOLD) then
        first_reach_step = n_steps
    end
    if max_prox >= 0.99 then
        collision_ticks = collision_ticks + 1
    end

    if is_on_black_spot() or max_light.value >= LIGHT_REACHED_THRESHOLD then
        left_v = 0
        right_v = 0
        robot.leds.set_all_colors("green")
    else
        local v_light = schema_phototaxis()
        local v_obstacle = schema_obstacle_avoidance()
        local v_wander = schema_wander()

        local v_total = vector.vec2_polar_sum(v_light, v_obstacle)
        v_total = vector.vec2_polar_sum(v_total, v_wander)

        left_v, right_v = vector_to_wheels(v_total)
        set_status_leds(max_prox)
    end

    robot.wheels.set_velocity(left_v, right_v)
end

function reset()
    left_v = 0
    right_v = 0
    n_steps = 0
    wander_vector = {length = K_WANDER, angle = 0.0}
    robot.leds.set_all_colors("black")
end

function destroy()
    local final_dist = math.sqrt((robot.positioning.position.x - 2.0)^2 + robot.positioning.position.y^2)
    log(string.format("[PERF_METRIC] Reached: %s, ReachStep: %d, FinalDistance: %.4f, CollisionTicks: %d", 
        tostring(first_reach_step ~= -1), first_reach_step, final_dist, collision_ticks))
end
