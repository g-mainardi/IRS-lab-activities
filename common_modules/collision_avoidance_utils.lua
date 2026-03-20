dofile("common_modules/common.lua")

-- 1 = 10cm, 0.1 = 1cm, 0.01 = 1mm
-- Each sensor has a range of 10cm and returns a reading composed of an angle in radians and a value in the range [0,1]. The angle corresponds to where the sensor is located in the body with respect to the front of the robot, which is the local x axis. Regarding the value, 0 corresponds to no object being detected by a sensor, while values > 0 mean that an object has been detected. The value increases as the robot gets closer to the object.
PROXIMITY_THRESHOLD = 0.8
COLLISION_THRESHOLD = 1

-- Track if the robot was avoiding an obstacle in the previous step
is_avoiding = false

function turnLeft()
    left_v = MAX_VELOCITY/5
    right_v = MAX_VELOCITY
end

function turnRight()
    left_v = MAX_VELOCITY
    right_v = MAX_VELOCITY/5
end

function getMaxProxValue()
    local max_prox_value = 0
    for i = 1, #robot.proximity do
        local v = robot.proximity[i].value
        if v > max_prox_value then
            max_prox_value = v
        end
    end
    return max_prox_value
end

function sumProxValuesInRange(from, to)
    local sum = 0
    for i = from, to do
        sum = sum + robot.proximity[i].value
    end
    return sum
end

function switchCollisionLeds(value)
    if value >= COLLISION_THRESHOLD then
        robot.leds.set_all_colors("red")
        -- log("Collision!")
    elseif value >= PROXIMITY_THRESHOLD then
        robot.leds.set_all_colors("orange")
        -- log("Near obstacle!")
    else
        robot.leds.set_all_colors("black")
        -- log("All safe...")
    end
end

-- Check for obstacles and override velocity if needed
-- Returns true if obstacle was detected
function avoidObstacles()
    local maxProxValue = getMaxProxValue()

    if maxProxValue >= PROXIMITY_THRESHOLD then
        -- Calculate the escape direction ONLY if we were not already avoiding an obstacle.
        -- If we are already avoiding, maintain the velocities set in the previous tick.
        if not is_avoiding then
            is_avoiding = true
            local left_sum = sumProxValuesInRange(1, 12)
            local right_sum = sumProxValuesInRange(13, 24)

            if left_sum == right_sum then
                if randomBool() then
                    turnLeft()
                else
                    turnRight()
                end
            elseif left_sum > right_sum then
                turnRight()
            else
                turnLeft()
            end
        end
    else 
        is_avoiding = false
    end

    if maxProxValue >= COLLISION_THRESHOLD then
        return true
    else
        return false
    end
end