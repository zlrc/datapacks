#> Warp from the nether
# @template tpotions:test_recall_dimensions
# @environment tpotions:no_spawn_chunks
# @timeout 200
# @dummy ~2 ~1 ~1

# Remove forceload on the current chunk
execute store success score #recall_dim.was_forceloaded tpotion_test_vars run forceload query ~ ~
execute if score #recall_dim.was_forceloaded tpotion_test_vars matches 1 run forceload remove ~ ~

# Take note of the number of forceloaded chunks
execute store result score #recall_dim.num_forceload_pre tpotion_test_vars run forceload query
execute in minecraft:the_nether store result score #recall_dim_nether.num_forceload_pre tpotion_test_vars run forceload query

# Set spawn point at the bed
execute at @s run dummy @s use block ^ ^ ^1
await data entity @s respawn

# Teleport to the nether roof
execute in minecraft:the_nether run tp @s ~ 128 ~
await not entity @s inside
await delay 1s

# Drink the potion
loot give @s loot tpotions:recall_potion
dummy @s use item

# Check the state of the data storage
await entity @s[tag=tpotions_recall_effect]
assert data storage tpotions:tmp {tp_success:1}
assert data storage tpotions:tmp {target: {dimension:"minecraft:overworld"}}

# Test that the player dummy has:
#   - Warped back inside the test structure
#   - Had all their temporary advancements and tags cleared
await entity @s inside
await delay 2s
assert entity @s[tag=!tpotions_recall_effect, advancements={tpotions:recall=false}] inside

# Make sure the number of forceloaded chunks haven't changed
execute store result score #recall_dim.num_forceload_post tpotion_test_vars run forceload query
execute in minecraft:the_nether store result score #recall_dim_nether.num_forceload_post tpotion_test_vars run forceload query
assert score #recall_dim.num_forceload_pre tpotion_test_vars = #recall_dim.num_forceload_post tpotion_test_vars
assert score #recall_dim_nether.num_forceload_pre tpotion_test_vars = #recall_dim_nether.num_forceload_post tpotion_test_vars

# Check that temporary markers have been cleared
assert not entity @e[tag=tpotions_forceload]

# Check that forceload flags have been cleared
assert not data storage tpotions:tmp forceload
assert not data storage tpotions:tmp current_is_forceloaded