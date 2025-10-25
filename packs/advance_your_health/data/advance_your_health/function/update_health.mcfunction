attribute @s minecraft:generic.max_health modifier remove advance_your_health:hearts
$attribute @s minecraft:generic.max_health modifier add advance_your_health:hearts $(value) add_value

# Apply regeneration effect to restore player to full health.
effect give @s minecraft:regeneration 3 5 true