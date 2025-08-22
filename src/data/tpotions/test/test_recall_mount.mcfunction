#> Warp while riding a mount
# @template tpotions:test_recall_mount
# @environment tpotions:test_common
# @timeout 600
# @dummy ~2 ~1 ~1

# Assign a test ID
function tpotions:test/assign_id

# Set spawn point at the bed
execute at @s run dummy @s use block ^ ^ ^1
await data entity @s respawn

# Teleport far away
spreadplayers ~ ~512 0 1 false @s
await delay 1s
assert not entity @s inside

# Summon a tamed horse with the same test ID
execute at @s summon minecraft:horse run function tpotions:test/link_entity with entity @p
execute at @s as @n[type=minecraft:horse] run data merge entity @s {Tame:true,DeathLootTable:"",equipment:{saddle:{id:"minecraft:saddle"}},drop_chances:{saddle:0f}}

# Check that the horse and dummy have been paired correctly
execute at @s run assert score @s tpotion_test_id = @n[type=minecraft:horse] tpotion_test_id

# Make the dummy ride the horse
execute at @s run ride @s mount @n[type=minecraft:horse]

# Wait a little bit
await delay 2s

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

# Check that they automatically dismounted by attempting to dismount them again
execute store result score #recall_mount.was_mounted tpotion_test_vars run ride @s dismount
assert score #recall_mount.was_mounted tpotion_test_vars matches 0

# Test that the dummy's horse has:
#   - *NOT* Warped back to the test structure with the dummy
#   - *NO* temporary tags assigned (or had them removed)
# No nearby horse should share the same test ID as the dummy
execute at @s at @e[type=minecraft:horse,distance=..12] run assert not score @s tpotion_test_id = @n[type=minecraft:horse] tpotion_test_id
# Teleport back and check that the horse is still there
spreadplayers ~ ~512 0 1 false @s
await delay 3s
execute at @s at @e[type=minecraft:horse,distance=..12] if score @s tpotion_test_id = @n[type=minecraft:horse] tpotion_test_id run assert entity @n[tag=!tpotions_follower,type=minecraft:horse]
# Double-check that neither are inside the test structure
assert not entity @s inside
assert not entity @e[type=minecraft:horse] inside

# Check that temporary markers have been cleared
assert not entity @e[tag=tpotions_forceload]

# Manual removal of the horse and dummy
execute at @s at @e[type=minecraft:horse] if score @s tpotion_test_id = @n[type=minecraft:horse] tpotion_test_id run kill @n[type=minecraft:horse]
await delay 1s
dummy @s leave