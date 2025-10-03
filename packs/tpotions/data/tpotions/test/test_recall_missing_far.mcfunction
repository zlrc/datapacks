#> Attempt warping to a missing bed in an "unloaded" chunk
# @template tpotions:test_recall_missing_far
# @environment tpotions:test_common
# @timeout 600
# @dummy ~2 ~1 ~1

# Take note of the number of forceloaded chunks
execute store result score #recall_missing_far.num_forceload_pre tpotion_test_vars run forceload query

# Teleport far away
spreadplayers ~512 ~512 0 1 false @s
await delay 1s
assert not entity @s inside

# Spawn a bed
execute at @s run setblock ~ ~ ~1 red_bed[part=foot,facing=south]
execute at @s run setblock ~ ~ ~2 red_bed[part=head,facing=south]

# Set spawn point at the bed
assert not data entity @s respawn
execute at @s run dummy @s use block ~ ~ ~2
await data entity @s respawn

# Destroy the bed
execute at @s run dummy @s mine ~ ~ ~1
execute at @s run await not block ~ ~ ~1 #minecraft:beds
execute at @s run assert not block ~ ~ ~2 #minecraft:beds
clear @s
execute at @s run kill @e[type=item,distance=..4]

# Drink the potion
loot give @s loot tpotions:recall_potion
dummy @s use item

# Check the state of the data storage
await entity @s[tag=tpotions_recall_effect]
assert data storage tpotions:tmp {tp_success:0}

# Test that the player dummy has:
#   - Warped somewhere outside the test structure
#   - Warped nowhere near where the bed was
await delay 2s
assert not entity @s inside
execute positioned ~512 ~ ~512 run assert not entity @s[distance=..128]

# Drink another potion
loot give @s loot tpotions:recall_potion
dummy @s selectslot 2
execute if loaded ~512 ~ ~512 run fail "Chunk that originally contained the bed is loaded, therefore this test is invalid"
dummy @s use item

# Check the state of the data storage (again)
await entity @s[tag=tpotions_recall_effect]
assert data storage tpotions:tmp {tp_success:0}

# Test that the player dummy is not where the bed was
await delay 2s
execute positioned ~512 ~ ~512 run assert not entity @s[distance=..128]
assert not entity @s inside

# Verify tags and advancements have been properly removed
assert entity @s[tag=!tpotions_warp_to_spawn]
assert entity @s[tag=!tpotions_recall_effect, advancements={tpotions:recall=false}]

# Make sure the number of forceloaded chunks haven't changed
execute store result score #recall_missing_far.num_forceload_post tpotion_test_vars run forceload query
assert score #recall_missing_far.num_forceload_pre tpotion_test_vars = #recall_missing_far.num_forceload_post tpotion_test_vars

# Check that temporary markers have been cleared
assert not entity @e[tag=tpotions_forceload]

# Delete the dummy (since they are outside the test area)
dummy @s leave