# 16 Advancements
gamerule announceAdvancements false
advancement grant @s through minecraft:story/root
gamerule announceAdvancements true
execute unless score @s ayh_advancements matches 16 run return fail
execute unless entity @s[advancements={advance_your_health:level1=true}] run return fail
execute unless entity @s[advancements={advance_your_health:level2=true}] run return fail
execute unless entity @s[advancements={advance_your_health:level3=true}] run return fail
execute unless entity @s[advancements={advance_your_health:level4=false}] run return fail
return 1