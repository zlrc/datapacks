#> Warp with a standing pet follower, but with an obstructed bed
# @template tpotions:test_recall_obstructed
# @environment tpotions:test_common
# @timeout 600
# @dummy ~2 ~1 ~1

# Assign a test ID
function tpotions:test/assign_id

# Set spawn point at the bed
assert not data entity @s respawn
execute at @s run dummy @s use block ^ ^ ^1
await data entity @s respawn

# Move out of the way
tp @s ^2 ^1 ^8 180 0
assert block ^2 ^1 ^2 #minecraft:beds

# Summon a pet cat and assign it the owner's ID
execute at @s summon minecraft:cat run data modify entity @s Owner set from entity @p UUID
execute at @s run data merge entity @n[type=minecraft:cat] {DeathLootTable:""}

# Assign the cat the same test ID as its owner
execute at @s as @n[type=minecraft:cat] store result score @s tpotion_test_id if data entity @s Owner on owner run scoreboard players get @s tpotion_test_id

# Check that the cat and dummy have been paired correctly
execute at @s run assert score @s tpotion_test_id = @n[type=minecraft:cat] tpotion_test_id

# Obstruct the bed
fill ^ ^2 ^ ^4 ^4 ^5 minecraft:polished_blackstone

# Wait a bit to let the cat wander around
await delay 2s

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
await not entity @s inside
await delay 3s
assert not entity @s inside

# Test that the dummy's cat has:
#   - Warped outside the test structure with the dummy
execute at @s run assert entity @e[type=minecraft:cat,distance=..12]
execute at @s at @e[type=minecraft:cat,distance=..12] if score @s tpotion_test_id = @n[type=minecraft:cat] tpotion_test_id run assert entity @n[tag=!tpotions_follower,type=minecraft:cat]

# Verify tags and advancements have been properly removed
assert entity @s[tag=!tpotions_warp_to_spawn]
assert entity @s[tag=!tpotions_recall_effect, advancements={tpotions:recall=false}]
execute at @s at @e[type=minecraft:cat,distance=..12] if score @s tpotion_test_id = @n[type=minecraft:cat] tpotion_test_id run assert entity @n[tag=!tpotions_warp_to_spawn,type=minecraft:cat]

# Check that temporary markers have been cleared
assert not entity @e[tag=tpotions_forceload]

# Manual removal of the cat and dummy (since they are outside the test area)
execute at @s at @e[type=minecraft:cat] if score @s tpotion_test_id = @n[type=minecraft:cat] tpotion_test_id run kill @n[type=minecraft:cat]
await delay 1s
dummy @s leave