# This function teleports the executor to their respawn point

# Check if a warp is already in progress, return the function and wait if there is
execute if score #warp_in_progress tpotion_vars = #warp_in_progress tpotion_vars run tag @s add tpotions_waiting
execute if score #warp_in_progress tpotion_vars = #warp_in_progress tpotion_vars run return 1

# Set a mutex lock on the warp. Remove the waiting tag if the player has one.
scoreboard players set #warp_in_progress tpotion_vars 1
tag @s[tag=tpotions_waiting] remove tpotions_waiting

# Store the X and Z coordinates
execute store result storage tpotions:tmp target.x int 1 run data get entity @s respawn.pos[0]
execute store result storage tpotions:tmp target.z int 1 run data get entity @s respawn.pos[2]

# Increment the Y value before storing it
execute store result score #math_result tpotion_vars run data get entity @s respawn.pos[1]
scoreboard players add #math_result tpotion_vars 1
execute store result storage tpotions:tmp target.y int 1 run scoreboard players get #math_result tpotion_vars

# Store angle (rotated 180 degrees, as if they woke up from their bed)
execute store result score #math_result tpotion_vars run data get entity @s respawn.angle
scoreboard players add #math_result tpotion_vars 180
execute store result storage tpotions:tmp target.angle float 1 run scoreboard players get #math_result tpotion_vars

# Store spawn dimension (with minecraft:overworld as the fallback)
data modify storage tpotions:tmp target.dimension set value "minecraft:overworld"
data modify storage tpotions:tmp target.dimension set from entity @s respawn.dimension

# Give them temporary fall damage immunity
effect give @s minecraft:slow_falling 1 99 true

# Run the teleport function
function tpotions:macro/warp with storage tpotions:tmp target

# Revoke the advancement
advancement revoke @s only tpotions:recall