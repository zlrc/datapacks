# Initialize the datapack
scoreboard objectives add tpotion_vars dummy "Teleport Potions"
scoreboard players set #version tpotion_vars 1
data modify storage tpotions:tmp data_version set value 1

tellraw @a {text:"[TPotions]: Loaded!", color:"yellow", bold:true}