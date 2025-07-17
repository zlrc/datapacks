# Teleports all tagged entities to the world spawn
# Usage: must be executed as the server (e.g. via /schedule) in order to work.
execute in minecraft:overworld run spreadplayers ~ ~ 0 16 true @e[tag=tpotions_warp_to_spawn]
function tpotions:play_effects
tag @e[tag=tpotions_warp_to_spawn] remove tpotions_warp_to_spawn