dofile("common_modules/collision_avoidance_utils.lua")
dofile("common_modules/random_walk_utils.lua")

-- Aggregation parameters (initialized to the suggested values in the pdf)
MAXRANGE = 30 -- cm
MAX_VELOCITY = 10

W = 0.1
S = 0.01
PSmax = 0.99
PWmin = 0.005
alpha = 0.1
beta = 0.05

-- State variables
-- Possible states: "WANDERING", "STOPPED"
state = "WANDERING"
n_steps = 0
MOVE_STEPS = 15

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

function init()
    state = "WANDERING"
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
    
    if state == "WANDERING" then
        -- 1. SIGNAL presence as moving (0)
        robot.range_and_bearing.set_data(1, 0)
        robot.leds.set_all_colors("black")
        
        -- 2. Probability of stopping
        local p_s = math.min(PSmax, S + alpha * N)
        local t = robot.random.uniform()
        
        if t <= p_s then
            state = "STOPPED"
            left_v = 0
            right_v = 0
        else
            -- Continue wandering with collision avoidance
            local collision = avoidObstacles()
            if not collision and (n_steps % MOVE_STEPS == 0) then
                randomWalk()
            end
        end
        
    elseif state == "STOPPED" then
        -- 1. SIGNAL presence as stopped (1)
        robot.range_and_bearing.set_data(1, 1)
        robot.leds.set_all_colors("red")
        
        -- Stop motors
        left_v = 0
        right_v = 0
        
        -- 2. Probability of walking
        local p_w = math.max(PWmin, W - beta * N)
        local t = robot.random.uniform()
        
        if t <= p_w then
            state = "WANDERING"
            randomWalk()
        end
    end
    
    robot.wheels.set_velocity(left_v, right_v)
end

function reset()
    state = "WANDERING"
    n_steps = 0
    randomWalk()
    robot.wheels.set_velocity(left_v, right_v)
    robot.range_and_bearing.set_data(1, 0)
    robot.leds.set_all_colors("black")
end

function destroy()
    -- Clean up if needed
end
