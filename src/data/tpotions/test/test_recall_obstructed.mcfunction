#> Attempt warping to an obstructed bed
# @template tpotions:test_recall_obstructed
# @environment tpotions:test_common
# @timeout 600
# @dummy ~2 ~1 ~1

# Set spawn point at the bed
assert not data entity @s respawn
execute at @s run dummy @s use block ^ ^ ^1
await data entity @s respawn

# Move out of the way
tp @s ^2 ^1 ^8 180 0
assert block ^2 ^1 ^2 #minecraft:beds

# Obstruct the bed
fill ^ ^2 ^ ^4 ^4 ^5 minecraft:polished_blackstone

# Make sure they're still inside the test
assert entity @s inside

# Drink the potion
loot give @s loot tpotions:recall_potion
dummy @s use item

# Check the state of the data storage
await entity @s[tag=tpotions_recall_effect]
assert data storage tpotions:tmp {tp_success:0}

# Test that the player dummy has:
#   - Warped outside the test structure
await delay 2s
assert not entity @s inside

# Verify tags and advancements have been properly removed
assert entity @s[tag=!tpotions_warp_to_spawn]
assert entity @s[tag=!tpotions_recall_effect, advancements={tpotions:recall=false}]

# Delete the dummy (since they are outside the test area)
dummy @s leave