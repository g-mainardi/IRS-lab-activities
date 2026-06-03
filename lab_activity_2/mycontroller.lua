dofile("common_modules/collision_avoidance_utils.lua")
dofile("common_modules/photo_taxis_utils.lua")
dofile("common_modules/random_walk_utils.lua")

-- Put your global variables here
MOVE_STEPS = 15
MAX_VELOCITY = 10

n_steps = 0

--[[ This function is executed every time you press the 'execute'
     button ]]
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

    local current_dist = math.sqrt((robot.positioning.position.x - 1.5)^2 + robot.positioning.position.y^2)
    if first_reach_step == -1 and current_dist <= 0.25 then
        first_reach_step = n_steps
    end
    if getMaxProxValue() >= 0.99 then
        collision_ticks = collision_ticks + 1
    end

    local collision = avoidObstacles()    

    if n_steps % MOVE_STEPS == 0 then 
        if collision then
            log("Collision detected!")
            robot.leds.set_all_colors("red")
        else
            if not is_avoiding then
                seekLight()
            end
            robot.leds.set_all_colors("black")
        end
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
    local final_dist = math.sqrt((robot.positioning.position.x - 1.5)^2 + robot.positioning.position.y^2)
    log(string.format("[PERF_METRIC] Reached: %s, ReachStep: %d, FinalDistance: %.4f, CollisionTicks: %d", 
        tostring(first_reach_step ~= -1), first_reach_step, final_dist, collision_ticks))
end