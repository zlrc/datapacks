# Initialize the scoreboard.
scoreboard objectives add ayh_advancements dummy "Advancements"

# Check if the datapack has been initialized already, and stop execution if so.
execute if score #init ayh_advancements matches 1 run return 1

# Set scoreboard format version (for checking if updates are needed)
scoreboard players set #version ayh_advancements 1

# Initialize variables.
scoreboard players set #lv1 ayh_advancements 5
scoreboard players set #lv2 ayh_advancements 10
scoreboard players set #lv3 ayh_advancements 15
scoreboard players set #lv4 ayh_advancements 20
scoreboard players set #lv5 ayh_advancements 30
scoreboard players set #lv6 ayh_advancements 40
scoreboard players set #lv7 ayh_advancements 50
scoreboard players set #lv8 ayh_advancements 60
scoreboard players set #lv9 ayh_advancements 75
scoreboard players set #lv10 ayh_advancements 90

# Mark datapack as initialized.
scoreboard players set #init ayh_advancements 1