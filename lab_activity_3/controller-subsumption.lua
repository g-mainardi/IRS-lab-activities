-- test-subs.lua
MOVE_STEPS = 15
MAX_VELOCITY = 15

dofile("common_modules/collision_avoidance_utils.lua")
dofile("common_modules/photo_taxis_utils.lua")
dofile("common_modules/random_walk_utils.lua")
dofile("common_modules/velocities.lua")

PROXIMITY_THRESHOLD = 0.8
COLLISION_THRESHOLD = 1
LIGHT_THRESHOLD = 0.02
GROUND_THRESHOLD = 0.2

left_v = 0
right_v = 0

n_steps = 0

function L0_Wander(v)
    return {left = robot.random.uniform(0, MAX_VELOCITY), 
            right = robot.random.uniform(0, MAX_VELOCITY)}
end

function L1_Phototaxis(v)
    max_light = getMaxLight()

    if max_light.value > LIGHT_THRESHOLD then
        -- log("Light detected! Value: " .. max_light.value)
        if max_light.id == 1 or max_light.id == 24 then
            return STRAIGHT_FAST
        elseif max_light.id > 0 and max_light.id < 13 then
            return LEFT_FAST
        else
            return RIGHT_FAST
        end
    end
    -- log("No light detected. Value: " .. max_light.value)
    return v
end

function L2_CollisionAvoidance(v)
    local max_prox = getMaxProxValue()

    switchCollisionLeds(max_prox)

    if max_prox > PROXIMITY_THRESHOLD then
        local left_sum = sumProxValuesInRange(1, 12)
        local right_sum = sumProxValuesInRange(13, 24)

        if left_sum == right_sum then
            if randomBool() then
                return LEFT_SLOW
            else
                return RIGHT_SLOW
            end
        elseif left_sum > right_sum then
            return RIGHT_SLOW
        else
            return LEFT_SLOW
        end
    end
    return v
end

function isOnSpot()
    for i=1,4 do
        if robot.motor_ground[i].value >= GROUND_THRESHOLD then
            return false
        end
    end
    return true
end

function L3_Halt(v)
    if isOnSpot() then
        robot.leds.set_all_colors("green")
        return STOP
    end
    return v
end

function init()
    is_avoiding = false
    seekLight()
    robot.wheels.set_velocity(left_v, right_v)
    n_steps = 0
    first_reach_step = -1
    collision_ticks = 0
    robot.leds.set_all_colors("black")
end

function step()
    n_steps = n_steps + 1

    if first_reach_step == -1 and isOnSpot() then
        first_reach_step = n_steps
    end
    if getMaxProxValue() >= 0.99 then
        collision_ticks = collision_ticks + 1
    end

    -- local v = {left=robot.wheels.velocity_left, right=robot.wheels.velocity_right}
    if n_steps % MOVE_STEPS == 0 then
    -- Calculate the final speed by nesting function calls (Priority relay)
        local v = L3_Halt(L2_CollisionAvoidance(L1_Phototaxis(L0_Wander({left=0, right=0}))))
        left_v = v.left
        right_v = v.right
    end
    robot.wheels.set_velocity(left_v, right_v)
end

function reset()
    is_avoiding = false
    randomWalk()
    robot.wheels.set_velocity(left_v, right_v)
    n_steps = 0
    robot.leds.set_all_colors("black")
end

function destroy()
    local final_dist = math.sqrt((robot.positioning.position.x - 2.0)^2 + robot.positioning.position.y^2)
    log(string.format("[PERF_METRIC] Reached: %s, ReachStep: %d, FinalDistance: %.4f, CollisionTicks: %d", 
        tostring(first_reach_step ~= -1), first_reach_step, final_dist, collision_ticks))
end