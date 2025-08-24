# Cleanup procedures that need to be delayed and executed by the server
tag @e[tag=tpotions_follower] remove tpotions_follower
execute at @e[tag=tpotions_forceload] run function tpotions:unload_chunk

# Execute warp on any waiting players
scoreboard players reset #warp_in_progress tpotion_vars
execute as @a[tag=tpotions_waiting] at @s run function tpotions:warp