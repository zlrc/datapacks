# Delete the scoreboard objective.
scoreboard players reset * tpotion_vars
scoreboard objectives remove tpotion_vars

# Delete data storage
data modify storage tpotions:tmp {} set value {}
data remove storage tpotions:tmp {}

# Kill any leftover markers
function tpotions:warp_cleanup_deferred

# Clear tags
tag @e[tag=tpotions_follower] remove tpotions_follower
tag @e[tag=tpotions_forceload] remove tpotions_forceload
tag @e[tag=tpotions_recall_effect] remove tpotions_recall_effect
tag @e[tag=tpotions_return_effect] remove tpotions_return_effect
tag @e[tag=tpotions_warp_to_spawn] remove tpotions_warp_to_spawn

# Uninstall Message
tellraw @s [{text:"Teleport Potions ", bold:true, color:"aqua"}, {text:"has successfully uninstalled. It can now be cleanly removed from the datapack folder. If the datapack is not removed, it will reinstall on the next reload.", color:"white", bold:false}]
