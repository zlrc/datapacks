# All levels unlocked
scoreboard players set @s ayh_advancements 89
function advance_your_health:increment_score

execute unless entity @s[advancements={advance_your_health:level1=true}] run return fail
execute unless entity @s[advancements={advance_your_health:level2=true}] run return fail
execute unless entity @s[advancements={advance_your_health:level3=true}] run return fail
execute unless entity @s[advancements={advance_your_health:level4=true}] run return fail
execute unless entity @s[advancements={advance_your_health:level5=true}] run return fail
execute unless entity @s[advancements={advance_your_health:level6=true}] run return fail
execute unless entity @s[advancements={advance_your_health:level7=true}] run return fail
execute unless entity @s[advancements={advance_your_health:level8=true}] run return fail
execute unless entity @s[advancements={advance_your_health:level9=true}] run return fail
execute unless entity @s[advancements={advance_your_health:level10=true}] run return fail

return 1