dofile("collision_avoidance_utils.lua")
dofile("random_walk_utils.lua")

-- Aggregation parameters (initialized to the suggested values in the pdf)
MAXRANGE = 30 -- cm: The maximum range of the range-and-bearing sensor to detect neighbors
MAX_VELOCITY = 10

W = 0.1       -- Spontaneous walking probability (base chance to leave a cluster)
S = 0.01      -- Spontaneous stopping probability (base chance to stop while wandering)
PSmax = 0.99  -- Maximum allowable stopping probability
PWmin = 0.005 -- Minimum allowable walking probability
alpha = 0.1   -- Positive feedback weight (increases stopping probability per stopped neighbor)
beta = 0.05   -- Negative feedback weight (decreases walking probability per stopped neighbor)

-- State variables
-- Possible states: 0 = STOPPED, 1 = WANDERING
STATE_STOPPED = 0
STATE_WANDERING = 1

state = STATE_WANDERING
n_steps = 0
MOVE_STEPS = 15

-- Modifiers applied when the robot is on a black spot (ground sensor detects dark):
-- Ds: additional bonus added to the probability of stopping (p_s), i.e. increases
--     the chance to transition from WANDERING -> STOPPED when on the spot.
-- Dw: penalty applied to the probability of walking (p_w) by being subtracted,
--     i.e. decreases the chance to transition from STOPPED -> WANDERING when on the spot.
-- Both are unitless probability adjustments.  
Ds = 0.50
Dw = 0.10

-- Helper function: Count stopped robots sensed nearby
function CountRAB()
  local number_robot_sensed = 0
  for i = 1, #robot.range_and_bearing do
    if robot.range_and_bearing[i].range < MAXRANGE and
       robot.range_and_bearing[i].data[1] == 1 then
      number_robot_sensed = number_robot_sensed + 1
    end
  end
  return number_robot_sensed
end

function isOnBlackSpot()
    local black_detected = false
    for i = 1, 4 do
        if robot.motor_ground[i].value < 0.5 then
            black_detected = true
            break
        end
    end
    return black_detected
end

function init()
    state = STATE_WANDERING
    n_steps = 0
    
    -- Set initial random velocity
    randomWalk()
    robot.wheels.set_velocity(left_v, right_v)
    
    -- In "WANDERING" state, signal we are moving (value 0 on byte 1)
    robot.range_and_bearing.set_data(1, 0)
    robot.leds.set_all_colors("black")
end

function step()
    n_steps = n_steps + 1
    
    local N = CountRAB()
    
    local d_s = 0
    local d_w = 0
    if isOnBlackSpot() then
        d_s = Ds
        d_w = Dw
    end

    if state == STATE_WANDERING then
        -- 1. SIGNAL presence as moving (0)
        robot.range_and_bearing.set_data(1, 0)
        robot.leds.set_all_colors("black")
        
        -- 2. Probability of stopping
        local p_s = math.min(PSmax, S + alpha * N + d_s)
        local t = robot.random.uniform()
        
        if t <= p_s then
            state = STATE_STOPPED
            left_v = 0
            right_v = 0
        else
            -- Continue wandering with collision avoidance
            local collision = avoidObstacles()
            if not collision and (n_steps % MOVE_STEPS == 0) then
                randomWalk()
            end
        end
        
    elseif state == STATE_STOPPED then
        -- 1. SIGNAL presence as stopped (1)
        robot.range_and_bearing.set_data(1, 1)
        robot.leds.set_all_colors("red")
        
        -- Stop motors
        left_v = 0
        right_v = 0
        
        -- 2. Probability of walking
        local p_w = math.max(PWmin, W - beta * N - d_w)
        local t = robot.random.uniform()
        
        if t <= p_w then
            state = STATE_WANDERING
            randomWalk()
        end
    end
    
    robot.wheels.set_velocity(left_v, right_v)
end

function reset()
    state = STATE_WANDERING
    n_steps = 0
    randomWalk()
    robot.wheels.set_velocity(left_v, right_v)
    robot.range_and_bearing.set_data(1, 0)
    robot.leds.set_all_colors("black")
end

function destroy()
    if state == STATE_STOPPED then
        if robot.positioning then
            log(string.format("[RESULT] Robot %s stopped at x: %.2f, y: %.2f", robot.id, robot.positioning.position.x, robot.positioning.position.y))
        else
            log(string.format("[RESULT] Robot %s stopped but no positioning sensor available.", robot.id))
        end
    end
end
