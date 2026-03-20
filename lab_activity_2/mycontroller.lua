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
    robot.leds.set_all_colors("black")
end

function step()
    n_steps = n_steps + 1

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
   -- Clean up your mess if necessary
end