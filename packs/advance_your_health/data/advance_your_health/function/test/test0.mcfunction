# Control test; should always fail.
execute unless score #init ayh_advancements matches 1 run return 1
execute if entity @s run return fail
return 1