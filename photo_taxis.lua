-- Put your global variables here

MOVE_STEPS = 15
MAX_VELOCITY = 10
LIGHT_THRESHOLD = 1.5

n_steps = 0

function getMaxLightId()
	max_light_id = 0
	max_light_value = 0
	for i=1,#robot.light do
		if robot.light[i].value > max_light_value then
			max_light_id = i
			max_light_value = robot.light[i].value
		end
	end
	return max_light_id
end

function findNewDirection()
	max_light_id = getMaxLightId()
	
	if max_light_id == 1 or max_light_id == 24 then
		left_v = MAX_VELOCITY
		right_v = MAX_VELOCITY
	elseif max_light_id > 0 and max_light_id < 13 then
		left_v = 0
		right_v = MAX_VELOCITY
	else
		left_v = MAX_VELOCITY
		right_v = 0
	end
end


--[[ This function is executed every time you press the 'execute'
     button ]]
function init()
	findNewDirection()
	robot.wheels.set_velocity(left_v,right_v)
	n_steps = 0
end



--[[ This function is executed at each time step
     It must contain the logic of your controller ]]
function step()
	n_steps = n_steps + 1
	if n_steps % MOVE_STEPS == 0 then
		findNewDirection()
	end
	robot.wheels.set_velocity(left_v,right_v)
	light_front = robot.light[1].value + robot.light[24].value
	log("robot.light_front = " .. light_front)
end



--[[ This function is executed every time you press the 'reset'
     button in the GUI. It is supposed to restore the state
     of the controller to whatever it was right after init() was
     called. The state of sensors and actuators is reset
     automatically by ARGoS. ]]
function reset()
	findNewDirection()
	robot.wheels.set_velocity(left_v,right_v)
	n_steps = 0
end



--[[ This function is executed only once, when the robot is removed
     from the simulation ]]
function destroy()
   -- put your code here
end
