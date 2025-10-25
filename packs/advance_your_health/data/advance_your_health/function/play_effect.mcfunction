# Spawns particles and plays a sound to indicate that max health has been upgraded.
particle minecraft:trial_spawner_detection ~ ~ ~ 0.1 0.5 0.1 0.03 20
particle minecraft:small_flame ~ ~1 ~ 0.25 0.5 0.25 0.025 10
particle minecraft:heart ^ ^1 ^1 0 0 0 1 1 normal @s
playsound minecraft:entity.breeze.wind_burst player @p ~ ~2 ~ 0.25 0.1 0
playsound minecraft:block.enchantment_table.use player @p ~ ~2 ~ 0.25 0.85 0
playsound minecraft:entity.player.levelup player @p ~ ~2 ~ 0.25 1.5 0