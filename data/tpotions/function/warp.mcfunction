# This function teleports the executor to their respawn point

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