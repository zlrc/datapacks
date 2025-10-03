#> Warp to a respawn anchor in the nether
# @template tpotions:test_recall_anchor
# @environment tpotions:test_common
# @timeout 600
# @dummy ~2 ~1 ~1

# Take note of the number of forceloaded chunks
execute store result score #recall_anchor.num_forceload_pre tpotion_test_vars run forceload query
execute in minecraft:the_nether store result score #recall_anchor_nether.num_forceload_pre tpotion_test_vars run forceload query

# Teleport to the nether roof
execute in minecraft:the_nether run tp @s 0 128 512
await not entity @s inside
await delay 1s

# Spawn a respawn anchor
execute in minecraft:the_nether run setblock 1 129 512 respawn_anchor[charges=4]

# Set spawn point at the anchor
execute in minecraft:the_nether at @s run dummy @s use block 1 129 512
await data entity @s respawn

# Warp back to the test structure
tp @s ~2 ~1 ~1
await entity @s inside

# Drink the potion
loot give @s loot tpotions:recall_potion
dummy @s use item

# Check the state of the data storage
await entity @s[tag=tpotions_recall_effect]
assert data storage tpotions:tmp {tp_success:1}
assert data storage tpotions:tmp {target: {dimension:"minecraft:the_nether"}}

# Test that the player dummy has:
#   - Warped out of the test structure
#   - Teleported within 2 blocks from the respawn anchor
#   - Had all their temporary advancements and tags cleared
await not entity @s inside
await delay 2s
execute in minecraft:the_nether positioned 1 129 512 run assert entity @s[distance=..4]
assert entity @s[tag=!tpotions_recall_effect, advancements={tpotions:recall=false}]

# Make sure the number of forceloaded chunks haven't changed
execute store result score #recall_anchor.num_forceload_post tpotion_test_vars run forceload query
execute in minecraft:the_nether store result score #recall_anchor_nether.num_forceload_post tpotion_test_vars run forceload query
assert score #recall_anchor.num_forceload_pre tpotion_test_vars = #recall_anchor.num_forceload_post tpotion_test_vars
assert score #recall_anchor_nether.num_forceload_pre tpotion_test_vars = #recall_anchor_nether.num_forceload_post tpotion_test_vars

# Check that temporary markers have been cleared
assert not entity @e[tag=tpotions_forceload]

# Remove the respawn anchor
execute in minecraft:the_nether run forceload add 1 512
await delay 1s
execute in minecraft:the_nether run setblock 1 129 512 air strict
execute in minecraft:the_nether run await block 1 129 512 air
execute in minecraft:the_nether run forceload remove 1 512

# Delete the dummy (since they are outside the test area)
dummy @s leave