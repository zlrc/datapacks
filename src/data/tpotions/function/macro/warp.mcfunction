# Warps @s to the target destination with the following data:
# x, y, z, dimension, angle

# Forceload chunks
$execute in $(dimension) unless loaded $(x) $(y) $(z) run data modify storage tpotions:tmp forceload set value true
# ...at the target destination
$execute in $(dimension) unless loaded $(x) $(y) $(z) run forceload add $(x) $(z)
$execute in $(dimension) if data storage tpotions:tmp {forceload:true} run summon minecraft:marker $(x) $(y) $(z) {Tags:["tpotions_forceload"]}
# ...at the player's location
execute store success storage tpotions:tmp current_is_forceloaded int 1 run forceload query ~ ~
execute unless data storage tpotions:tmp current_is_forceloaded run summon minecraft:marker ~ ~ ~ {Tags:["tpotions_forceload"]}
execute at @e[tag=tpotions_forceload] run forceload add ~ ~

# Check for a respawn block
data modify storage tpotions:tmp tp_success set value 1
$execute in $(dimension) positioned $(x) $(y) $(z) unless block ~ ~-1 ~ #minecraft:beds unless block ~ ~-1 ~ minecraft:respawn_anchor run data modify storage tpotions:tmp tp_success set value 0

# Tag any pets following the player
execute as @e[distance=..12,nbt={Sitting:0b}] if data entity @s Owner unless data entity @s leash[0] run tag @s add tpotions_follower

# Attempt to teleport
tag @s add tpotions_recall_effect
function tpotions:play_effects
$tp @s ~ ~ ~ $(angle) 0
$execute if data storage tpotions:tmp {tp_success:1} store success storage tpotions:tmp tp_success int 1 in $(dimension) run spreadplayers $(x) $(z) 0 1 under $(y) true @s
tag @s add tpotions_recall_effect
execute if data storage tpotions:tmp {tp_success:1} run tp @e[tag=tpotions_follower] @s
execute if data storage tpotions:tmp {tp_success:1} run schedule function tpotions:play_effects 1t replace

# Unload chunks & related cleanup
schedule function tpotions:warp_cleanup_deferred 1s replace
data remove storage tpotions:tmp forceload
data remove storage tpotions:tmp current_is_forceloaded

# If teleporting to their spawn failed, send player to the world spawn instead.
execute if data storage tpotions:tmp {tp_success:1} run return 1
tellraw @s "You have no home bed or charged respawn anchor, or it was obstructed"
tag @s add tpotions_warp_to_spawn
execute as @e[distance=..12,nbt={Sitting:0b}] if data entity @s Owner unless data entity @s leash[0] run tag @s add tpotions_warp_to_spawn
schedule function tpotions:warp_to_spawn 1t replace