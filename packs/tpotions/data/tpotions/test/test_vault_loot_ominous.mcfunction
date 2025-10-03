#> Test that the loot in an ominous vault is correct
# @template tpotions:test_vault_loot
# @environment tpotions:test_common
# @dummy ~2 ~1 ~1
# @optional

# Test for a recall potion (roughly 1 every 4 vaults; 0 among 16 should be fairly rare)
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
loot give @s loot minecraft:chests/trial_chambers/reward_ominous
await delay 1s
assert entity @s[nbt={Inventory:[{id:"minecraft:potion",components:{"minecraft:custom_data":{tpotion:"recall"}}}]}]

# Check for other rewards in that same pool (just in case)
execute if entity @s[nbt={Inventory:[{id:"minecraft:emerald"}]}] run scoreboard players add @s tpotion_test_vars 1
execute if entity @s[nbt={Inventory:[{id:"minecraft:wind_charge"}]}] run scoreboard players add @s tpotion_test_vars 1
execute if entity @s[nbt={Inventory:[{id:"minecraft:tipped_arrow"}]}] run scoreboard players add @s tpotion_test_vars 1
execute if entity @s[nbt={Inventory:[{id:"minecraft:diamond"}]}] run scoreboard players add @s tpotion_test_vars 1
execute if entity @s[nbt={Inventory:[{id:"minecraft:ominous_bottle"}]}] run scoreboard players add @s tpotion_test_vars 1

# Fail the test if the player received less than 4 of those items
execute if score @s tpotion_test_vars matches 0..3 run fail "Ominous vault did not dispense enough common loot!"