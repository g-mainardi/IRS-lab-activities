local nn = require "nn"

GENOME_FALLBACK = "-0.01758755337095369, 0.3419688113956616, 0.6173084691839579, -0.1120670735116832, 0.33114134958457464, 0.12388833089708864, -0.37550200993551847, 0.17325665269948726, -0.2645689789598312, 0.5590416825783837, 0.48629850958901777, 0.1527670245944331, -0.14336591338130258, -0.11201233566356955, 0.6502624756686741, 0.26620528507985364, -0.004425406506655044, 0.11440146844931395, -0.12060222707858913, 0.13371413394135406, -0.46622512615454204, -0.5440905484618962, -0.25575357401483656, 0.07307115575704631, -0.19140402186529767, -0.37823865946671253, 0.8080213073348012, -0.5463117857737592, -0.2882124052373993, -0.33706690825594704, 0.059687446466496624, 0.45750839179901553, 0.36926547923277836, 0.4299857670412302, -0.2498279619189274, -0.31592889371096733, -0.01893106507734321, 0.08469693351431287, -0.05647996562862783, 0.09007424752989264, -0.3599905610191264, 0.0683502473929213, -0.29767699625772875, 0.68666412388172, -0.1966090789370844, 0.1677070288257194, -0.17027643548531934, -0.19288443073107991, -0.0112176604680948, -0.23330946182255716"

local function read_first_line(file_path)
	local file = io.open(file_path, "r")
	if file == nil then
		return nil
	end
	local line = file:read("*l")
	file:close()
	if line == nil or line == "" then
		return nil
	end
	return line
end

local function load_genome_from_file_or_module()
	local genome_file = os.getenv("GENOME_FILE")
	if genome_file ~= nil and genome_file ~= "" then
		local from_env_file = read_first_line(genome_file)
		if from_env_file ~= nil then
			return from_env_file
		end
	end

	local ok, data = pcall(dofile, "best_genome.lua")
	if ok and type(data) == "table" and type(data.GENOME) == "string" and data.GENOME ~= "" then
		return data.GENOME
	end

	local ok_generated, data_generated = pcall(dofile, "generated/ga/best_genome.lua")
	if ok_generated and type(data_generated) == "table" and type(data_generated.GENOME) == "string" and data_generated.GENOME ~= "" then
		return data_generated.GENOME
	end

	local from_default_file = read_first_line("best_genome.txt")
	if from_default_file ~= nil then
		return from_default_file
	end

	local from_generated_file = read_first_line("generated/ga/best_genome.txt")
	if from_generated_file ~= nil then
		return from_generated_file
	end

	return nil
end

GENOME = load_genome_from_file_or_module() or GENOME_FALLBACK
MAX_VELOCITY = 15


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

function init()
	genome = {}
	for num in GENOME:gmatch("[^,]+") do
			table.insert(genome,tonumber(num))
	end
	net = nn.createNetwork(24,2,genome)
	n_steps = 0
	first_reach_step = -1
	collision_ticks = 0
end


function step()
	n_steps = n_steps + 1
	local input = {}
	for i=1,#robot.light do
		input[i] = robot.light[i].value
	end
	output = nn.forward(net,input)
	left_v = output[1] * MAX_VELOCITY
	right_v = output[2] * MAX_VELOCITY
	robot.wheels.set_velocity(left_v,right_v)

	local x = robot.positioning.position.x
	local y = robot.positioning.position.y
	local current_dist = math.sqrt((x - 2.0)^2 + y^2)
	if first_reach_step == -1 and current_dist <= 0.25 then
		first_reach_step = n_steps
	end
	if getMaxProxValue() >= 0.99 then
		collision_ticks = collision_ticks + 1
	end
end



function destroy()
  -- Output the Euclidean distance from the light
  -- DEPENDENCE: argos file
  local x = robot.positioning.position.x
  local y = robot.positioning.position.y
  local d = math.sqrt((x-2)^2 + y^2)
  local dmax = 6 -- sqrt(3^2+5^2)
  local fitness = (dmax-d)/dmax
  print(string.format("FITNESS:%.6f", fitness))
  log(string.format("[PERF_METRIC] Reached: %s, ReachStep: %d, FinalDistance: %.4f, CollisionTicks: %d", 
      tostring(first_reach_step ~= -1), first_reach_step, d, collision_ticks))
end
