#> Example Test
# @template minecraft:empty
# @environment minecraft:default
# @skyaccess
# @timeout 100
# @dummy ~0.5 ~ ~0.5
# @optional

await entity @s

await delay 3s

assert entity @s