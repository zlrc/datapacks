# Potion of Recall
execute at @a[tag=tpotions_recall_effect] run particle minecraft:poof ~ ~1 ~ 0.25 0.5 0.25 0.01 50 normal
execute at @a[tag=tpotions_recall_effect] as @a[distance=..16] run playsound minecraft:entity.breeze.jump player @a
tag @a[tag=tpotions_recall_effect] remove tpotions_recall_effect

# Potion of Returning
execute at @a[tag=tpotions_return_effect] run particle minecraft:portal ~ ~1 ~ 0.25 0.5 0.25 0.1 100 normal
execute at @a[tag=tpotions_return_effect] run playsound minecraft:entity.player.teleport player @a ~ ~ ~
tag @a[tag=tpotions_return_effect] remove tpotions_return_effect
