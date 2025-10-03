#> Warp with a standing pet follower (no forceloaded chunks)
# @template tpotions:test_recall_pet
# @environment tpotions:no_spawn_chunks
# @timeout 200
# @dummy ~2 ~1 ~1

# Assign a test ID
function tpotions:test/assign_id

# Remove forceload on the current chunk
execute store success score #recall_pet.was_forceloaded tpotion_test_vars run forceload query ~ ~
execute if score #recall_pet.was_forceloaded tpotion_test_vars matches 1 run forceload remove ~ ~

# Take note of the number of forceloaded chunks
execute store result score #recall_pet.num_forceload_pre tpotion_test_vars run forceload query

# Set spawn point at the bed
execute at @s run dummy @s use block ^ ^ ^1
await data entity @s respawn

# Teleport far away
spreadplayers ~ ~512 0 1 false @s
await delay 1s
assert not entity @s inside

# Summon a pet cat and assign it the owner's ID
execute at @s summon minecraft:cat run data modify entity @s Owner set from entity @p UUID

# Assign the cat the same test ID as its owner
execute at @s as @n[type=minecraft:cat] store result score @s tpotion_test_id if data entity @s Owner on owner run scoreboard players get @s tpotion_test_id

# Check that the cat and dummy have been paired correctly
execute at @s run assert score @s tpotion_test_id = @n[type=minecraft:cat] tpotion_test_id

# Wait a bit to let the cat wander around
await delay 5s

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

# Test that the dummy's cat has:
#   - Warped back to the test structure with the dummy (or is at least nearby)
#   - Had their temporary tags removed
execute at @s run assert entity @e[type=minecraft:cat,distance=..12]
execute at @e[type=minecraft:cat] if score @s tpotion_test_id = @n[type=minecraft:cat] tpotion_test_id run assert entity @n[tag=!tpotions_follower,distance=..12,type=minecraft:cat]

# Make sure the number of forceloaded chunks haven't changed
execute store result score #recall_pet.num_forceload_post tpotion_test_vars run forceload query
assert score #recall_pet.num_forceload_pre tpotion_test_vars = #recall_pet.num_forceload_post tpotion_test_vars

# Check that temporary markers have been cleared
assert not entity @e[tag=tpotions_forceload]

# Check that forceload flags have been cleared
assert not data storage tpotions:tmp forceload
assert not data storage tpotions:tmp current_is_forceloaded