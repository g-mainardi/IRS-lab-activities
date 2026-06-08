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

function getMaxLight()
	max_light_id = 0
	max_light_value = 0
	for i=1,#robot.light do
		if robot.light[i].value > max_light_value then
			max_light_id = i
			max_light_value = robot.light[i].value
		end
	end
	return {id = max_light_id, value = max_light_value}
end

function seekLight()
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