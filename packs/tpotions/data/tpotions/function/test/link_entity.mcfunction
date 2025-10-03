# Helper function to assign an entity (@s) the test ID of another entity.
# Example Usage: execute as <entity to assign ID to> run function <namespace>:test/link_entity with <source entity e.g. @p>
$data modify entity @s Owner set value $(UUID)
$execute store result score @s tpotion_test_id run scoreboard players get @e[nbt={UUID:$(UUID)},limit=1] tpotion_test_id