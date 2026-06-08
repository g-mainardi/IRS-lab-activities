function getMaxLight()
	local max_light_id = 0
	local max_light_value = 0
	for i=1,#robot.light do
		if robot.light[i].value > max_light_value then
			max_light_id = i
			max_light_value = robot.light[i].value
		end
	end
	return {id = max_light_id, value = max_light_value}
end