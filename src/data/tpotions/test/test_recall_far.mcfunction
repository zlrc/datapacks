#> Warp to & from unloaded chunks
# @template tpotions:test_recall_far
# @environment tpotions:no_spawn_chunks
# @skyaccess
# @timeout 200
# @dummy ~2 ~1 ~1

# Remove forceload on the current chunk
execute store success score #recall_far.was_forceloaded tpotion_test_vars run forceload query ~ ~
execute if score #recall_far.was_forceloaded tpotion_test_vars matches 1 run forceload remove ~ ~

# Take note of the number of forceloaded chunks
execute store result score #recall_far.num_forceload_pre tpotion_test_vars run forceload query

# Set spawn point at the bed
execute at @s run dummy @s use block ^ ^ ^1
await data entity @s respawn

# Teleport far away
spreadplayers ~ ~512 0 1 false @s
await delay 1s
assert not entity @s inside

# Drink the potion
loot give @s loot tpotions:recall_potion
dummy @s use item

# Check the state of the data storage
await entity @s[tag=tpotions_recall_effect]
assert data storage tpotions:tmp {tp_success:1}

# Test that the player dummy has:
#   - Warped back inside the test structure
#   - Had all their temporary advancements and tags cleared
await entity @s inside
await delay 2s
assert entity @s[tag=!tpotions_recall_effect, advancements={tpotions:recall=false}] inside

# Make sure the number of forceloaded chunks haven't changed
execute store result score #recall_far.num_forceload_post tpotion_test_vars run forceload query
assert score #recall_far.num_forceload_pre tpotion_test_vars = #recall_far.num_forceload_post tpotion_test_vars

# Check that temporary markers have been cleared
assert not entity @e[tag=tpotions_forceload]

# Check that forceload flags have been cleared
assert not data storage tpotions:tmp forceload
assert not data storage tpotions:tmp current_is_forceloaded

# Clear the scoreboard
scoreboard players reset #recall_far.was_forceloaded tpotion_test_vars
scoreboard players reset #recall_far.num_forceload_pre tpotion_test_vars
scoreboard players reset #recall_far.num_forceload_post tpotion_test_vars