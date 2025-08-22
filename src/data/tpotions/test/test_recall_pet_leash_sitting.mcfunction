#> Warp while a sitting pet follower is leashed to the player
# @template tpotions:test_recall_pet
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

# Summon a pet cat and assign it the owner's ID
execute at @s summon minecraft:cat run function tpotions:test/link_entity with entity @p

# Check that the cat and dummy have been paired correctly
execute at @s run assert score @s tpotion_test_id = @n[type=minecraft:cat] tpotion_test_id

# Make the cat sit and leash it to the dummy, then wait a little bit
execute at @s run data merge entity @n[type=minecraft:cat] {Sitting:true,DeathLootTable:""}
execute at @s run data modify entity @n[type=minecraft:cat] leash.UUID set from entity @s UUID
execute at @s run assert data entity @n[type=minecraft:cat] leash.UUID
await delay 5s

# Drink the potion
loot give @s loot tpotions:recall_potion
dummy @s use item

# Test that the player dummy has:
#   - Warped back inside the test structure
#   - Had all their temporary advancements and tags cleared
await entity @s inside
await delay 3s
assert entity @s[tag=!tpotions_recall_effect, advancements={tpotions:recall=false}] inside

# Test that the dummy's cat has:
#   - *NOT* Warped back to the test structure with the dummy
#   - *NO* temporary tags assigned (or had them removed)
# No nearby cat should share the same test ID as the dummy
execute at @s at @e[type=minecraft:cat,distance=..12] run assert not score @s tpotion_test_id = @n[type=minecraft:cat] tpotion_test_id
# Teleport back and check that the cat is still there
spreadplayers ~ ~512 0 1 false @s
await delay 3s
execute at @s at @e[type=minecraft:cat,distance=..12] if score @s tpotion_test_id = @n[type=minecraft:cat] tpotion_test_id run assert entity @n[tag=!tpotions_follower,type=minecraft:cat,nbt={Sitting:true}]
execute at @s at @e[type=minecraft:cat,distance=..12] if score @s tpotion_test_id = @n[type=minecraft:cat] tpotion_test_id run assert not data entity @n[type=minecraft:cat] leash.UUID
# Double-check that neither are inside the test structure
assert not entity @s inside
assert not entity @e[type=minecraft:cat,nbt={Sitting:true}] inside

# Check that temporary markers have been cleared (note: this may include markers from nearby tests)
assert not entity @e[tag=tpotions_forceload]

# Manual removal of the cat and dummy
execute at @s at @e[type=minecraft:cat] if score @s tpotion_test_id = @n[type=minecraft:cat] tpotion_test_id run kill @n[type=minecraft:cat]
await delay 1s
execute at @s run kill @e[type=item,distance=..12]
dummy @s leave