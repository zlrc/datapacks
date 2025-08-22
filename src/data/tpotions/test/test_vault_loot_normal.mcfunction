#> Test that the loot in a regular trial vault is correct
# @template tpotions:test_vault_loot
# @environment tpotions:test_common
# @dummy ~2 ~1 ~1
# @optional

# Test for a recall potion (roughly 1 every 6 vaults; 0 among 18 should be fairly rare)
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
loot give @s loot minecraft:chests/trial_chambers/reward
await delay 1s
assert entity @s[nbt={Inventory:[{id:"minecraft:potion",components:{"minecraft:custom_data":{tpotion:"recall"}}}]}]

# Check for other rewards in that same pool (just in case)
execute if entity @s[nbt={Inventory:[{id:"minecraft:shield"}]}] run scoreboard players add @s tpotion_test_vars 1
execute if entity @s[nbt={Inventory:[{id:"minecraft:bow"}]}] run scoreboard players add @s tpotion_test_vars 1
execute if entity @s[nbt={Inventory:[{id:"minecraft:golden_carrot"}]}] run scoreboard players add @s tpotion_test_vars 1
execute if entity @s[nbt={Inventory:[{id:"minecraft:enchanted_book"}]}] run scoreboard players add @s tpotion_test_vars 1
execute if entity @s[nbt={Inventory:[{id:"minecraft:crossbow"}]}] run scoreboard players add @s tpotion_test_vars 1
execute if entity @s[nbt={Inventory:[{id:"minecraft:iron_axe"}]}] run scoreboard players add @s tpotion_test_vars 1
execute if entity @s[nbt={Inventory:[{id:"minecraft:iron_chestplate"}]}] run scoreboard players add @s tpotion_test_vars 1
execute if entity @s[nbt={Inventory:[{id:"minecraft:diamond_axe"}]}] run scoreboard players add @s tpotion_test_vars 1
execute if entity @s[nbt={Inventory:[{id:"minecraft:diamond_chestplate"}]}] run scoreboard players add @s tpotion_test_vars 1

# Fail the test if the player received less than 3 of those items
execute if score @s tpotion_test_vars matches 0..2 run fail "Vault did not dispense enough rare loot!"