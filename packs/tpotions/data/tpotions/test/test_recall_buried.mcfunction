#> Warp to a bed surrounded by blocks on all four sides with air on top
# @template tpotions:test_recall_buried
# @environment tpotions:test_common
# @timeout 600
# @dummy ~2 ~1 ~1

# Set spawn point at the bed
execute at @s run dummy @s use block ^ ^-1 ^1 down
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