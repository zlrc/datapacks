# First 5 Advancements
gamerule announceAdvancements false
advancement grant @s only minecraft:story/root
advancement grant @s only minecraft:story/mine_stone
advancement grant @s only minecraft:story/upgrade_tools
advancement grant @s only minecraft:story/smelt_iron
advancement grant @s only minecraft:story/iron_tools
gamerule announceAdvancements true
execute unless score @s ayh_advancements matches 5 run return fail
execute unless entity @s[advancements={advance_your_health:level1=true}] run return fail
return 1