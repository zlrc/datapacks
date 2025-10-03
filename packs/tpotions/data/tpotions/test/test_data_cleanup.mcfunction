#> Asserts that all the scores, tags, and storage variables are in the correct, cleaned-up state
# @environment tpotions:test_common
# @timeout 900

# Take note of the number of forceloaded chunks
execute store result score #data_cleanup.num_forceload_pre tpotion_test_vars run forceload query

# Currently the longest timeout among the other tests is 600 ticks (30s)
await delay 700t

# Wait until any in-progress warps finish (just in case)
await not score #warp_in_progress tpotion_vars = #warp_in_progress tpotion_vars

# Advancements
assert not entity @a[advancements={tpotions:recall=true}]

# Scores
assert not score #warp_in_progress tpotion_vars = #warp_in_progress tpotion_vars

# Storage
assert not data storage tpotions:tmp forceload
assert not data storage tpotions:tmp current_is_forceloaded

# Tags
assert not entity @e[tag=tpotions_follower]
assert not entity @e[tag=tpotions_forceload]
assert not entity @e[tag=tpotions_recall_effect]
assert not entity @e[tag=tpotions_return_effect]
assert not entity @e[tag=tpotions_waiting]
assert not entity @e[tag=tpotions_warp_to_spawn]

# Forceloaded Chunks
execute store result score #data_cleanup.num_forceload_post tpotion_test_vars run forceload query
execute in minecraft:the_nether store result score #data_cleanup.num_forceload_nether tpotion_test_vars run forceload query
assert score #data_cleanup.num_forceload_pre tpotion_test_vars = #data_cleanup.num_forceload_post tpotion_test_vars
assert score #data_cleanup.num_forceload_nether tpotion_test_vars matches 0

# Check that all non-player test entities have been cleared
assert not entity @e[type=minecraft:marker]
execute as @e run assert not data entity @s Owner