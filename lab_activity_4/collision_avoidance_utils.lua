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