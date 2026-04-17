dofile("common_modules/common.lua")
dofile("common_modules/collision_avoidance_utils.lua")
dofile("common_modules/photo_taxis_utils.lua")
local vector = dofile("lab_activity_4/vector.lua")

--[[
Motor-schema controller:
1) Build an attractive vector towards the light (phototaxis schema).
2) Build a repulsive vector away from obstacles (avoidance schema).
3) Add a small random wander vector to avoid deadlocks/local symmetries.
4) Sum all schema vectors in polar form and convert the result into wheel speeds.
]]

MOVE_STEPS = 10
MAX_VELOCITY = 15

LIGHT_MIN_THRESHOLD = 0.02
LIGHT_REACHED_THRESHOLD = 0.95
GROUND_THRESHOLD = 0.2
PROX_SCHEMA_MIN = 0.02

K_LIGHT = 10.0
K_OBSTACLE = 24.0
K_WANDER = 0.30
K_V = 0.80
K_W = 2.20
MIN_FORWARD_SPEED = 1.20
MAX_ANGULAR_SPEED = 8.00

left_v = 0
right_v = 0
wheel_axis_length = 0
n_steps = 0

last_wander = {length = K_WANDER, angle = 0.0}

-- Bound a scalar value in [min_v, max_v].
function clamp(value, min_v, max_v)
    if value < min_v then
        return min_v
    end
    if value > max_v then
        return max_v
    end
    return value
end

-- Wrap an angle to [-pi, pi] to keep turning directions coherent.
function normalizeAngle(a)
    local two_pi = 2 * math.pi
    while a > math.pi do
        a = a - two_pi
    end
    while a < -math.pi do
        a = a + two_pi
    end
    return a
end

-- True when all ground sensors detect dark floor (black spot under the light).
function isOnSpot()
    for i = 1, 4 do
        if robot.motor_ground[i].value >= GROUND_THRESHOLD then
            return false
        end
    end
    return true
end

-- Phototaxis schema: sum per-sensor attractive light vectors.
function computePhototaxisVector()
    local result = {length = 0.0, angle = 0.0}

    for i = 1, #robot.light do
        local reading = robot.light[i]
        if reading.value > LIGHT_MIN_THRESHOLD then
            local vi = {
                length = K_LIGHT * reading.value,
                angle = reading.angle
            }
            result = vector.vec2_polar_sum(result, vi)
        end
    end

    return result
end

-- Obstacle-avoidance schema: sum repulsive vectors opposite to proximity angles.
function computeObstacleVector()
    local result = {length = 0.0, angle = 0.0}

    for i = 1, #robot.proximity do
        local reading = robot.proximity[i]
        if reading.value > PROX_SCHEMA_MIN then
            local vi = {
                length = K_OBSTACLE * reading.value * reading.value,
                angle = normalizeAngle(reading.angle + math.pi)
            }
            result = vector.vec2_polar_sum(result, vi)
        end
    end

    return result
end

-- Keep a weak random exploratory direction for a few ticks.
function updateWanderVector()
    if n_steps % MOVE_STEPS == 0 then
        last_wander = {
            length = K_WANDER,
            angle = robot.random.uniform(-math.pi, math.pi)
        }
    end
end

-- Convert schema vector (length, angle) to differential wheel speeds.
-- v = K_V * |V|, w = K_W * theta (clamped), then
-- vl = v - (L*w)/2, vr = v + (L*w)/2.
function schemaToWheels(v_schema)
    local heading = normalizeAngle(v_schema.angle)
    local translational = K_V * v_schema.length

    -- Reduce forward speed when the target direction is largely lateral/backward,
    -- but keep a positive drift so the robot does not spin indefinitely in place.
    if math.abs(heading) > math.pi / 2 then
        translational = translational * 0.25
    end

    translational = clamp(math.max(translational, MIN_FORWARD_SPEED), 0, MAX_VELOCITY)
    local angular = clamp(K_W * heading, -MAX_ANGULAR_SPEED, MAX_ANGULAR_SPEED)

    local vl = translational - (wheel_axis_length * angular) / 2
    local vr = translational + (wheel_axis_length * angular) / 2

    -- Keep wheel commands non-negative to promote arc turns and forward progress.
    return clamp(vl, 0, MAX_VELOCITY),
           clamp(vr, 0, MAX_VELOCITY)
end

-- ARGoS lifecycle: initialize state and cache wheel axis length L.
function init()
    wheel_axis_length = robot.wheels.axis_length
    n_steps = 0
    left_v = 0
    right_v = 0
    robot.leds.set_all_colors("black")
end

-- ARGoS lifecycle: execute one control tick.
-- If target is reached, halt; otherwise compose schemas and actuate wheels.
function step()
    n_steps = n_steps + 1

    local max_prox = getMaxProxValue()
    local max_light = getMaxLight()

    if isOnSpot() or max_light.value >= LIGHT_REACHED_THRESHOLD then
        left_v = 0
        right_v = 0
        robot.leds.set_all_colors("green")
    else
        updateWanderVector()

        local v_light = computePhototaxisVector()
        local v_obstacle = computeObstacleVector()
        local v_total = vector.vec2_polar_sum(v_light, v_obstacle)
        v_total = vector.vec2_polar_sum(v_total, last_wander)

        left_v, right_v = schemaToWheels(v_total)

        if max_prox >= COLLISION_THRESHOLD then
            robot.leds.set_all_colors("red")
        elseif max_prox >= PROXIMITY_THRESHOLD then
            robot.leds.set_all_colors("orange")
        else
            robot.leds.set_all_colors("black")
        end
    end

    robot.wheels.set_velocity(left_v, right_v)
end

-- ARGoS lifecycle: restore deterministic controller state.
function reset()
    n_steps = 0
    left_v = 0
    right_v = 0
    last_wander = {length = K_WANDER, angle = 0.0}
    robot.leds.set_all_colors("black")
end

-- ARGoS lifecycle: no cleanup required for this controller.
function destroy()
end