# Check scores and grant advancements where appropriate.

# 10
execute if entity @s[advancements={advance_your_health:level10=true}] run return 1
execute if score @s ayh_advancements >= #lv10 ayh_advancements as @s run function advance_your_health:update_health {value: 20}
execute if score @s ayh_advancements >= #lv10 ayh_advancements run return run advancement grant @s until advance_your_health:level10

# 9
execute if entity @s[advancements={advance_your_health:level9=true}] run return 1
execute if score @s ayh_advancements >= #lv9 ayh_advancements as @s run function advance_your_health:update_health {value: 18}
execute if score @s ayh_advancements >= #lv9 ayh_advancements run return run advancement grant @s until advance_your_health:level9

# 8
execute if entity @s[advancements={advance_your_health:level8=true}] run return 1
execute if score @s ayh_advancements >= #lv8 ayh_advancements as @s run function advance_your_health:update_health {value: 16}
execute if score @s ayh_advancements >= #lv8 ayh_advancements run return run advancement grant @s until advance_your_health:level8

# 7
execute if entity @s[advancements={advance_your_health:level7=true}] run return 1
execute if score @s ayh_advancements >= #lv7 ayh_advancements as @s run function advance_your_health:update_health {value: 14}
execute if score @s ayh_advancements >= #lv7 ayh_advancements run return run advancement grant @s until advance_your_health:level7

# 6
execute if entity @s[advancements={advance_your_health:level6=true}] run return 1
execute if score @s ayh_advancements >= #lv6 ayh_advancements as @s run function advance_your_health:update_health {value: 12}
execute if score @s ayh_advancements >= #lv6 ayh_advancements run return run advancement grant @s until advance_your_health:level6

# 5
execute if entity @s[advancements={advance_your_health:level5=true}] run return 1
execute if score @s ayh_advancements >= #lv5 ayh_advancements as @s run function advance_your_health:update_health {value: 10}
execute if score @s ayh_advancements >= #lv5 ayh_advancements run return run advancement grant @s until advance_your_health:level5

# 4
execute if entity @s[advancements={advance_your_health:level4=true}] run return 1
execute if score @s ayh_advancements >= #lv4 ayh_advancements as @s run function advance_your_health:update_health {value: 8}
execute if score @s ayh_advancements >= #lv4 ayh_advancements run return run advancement grant @s until advance_your_health:level4

# 3
execute if entity @s[advancements={advance_your_health:level3=true}] run return 1
execute if score @s ayh_advancements >= #lv3 ayh_advancements as @s run function advance_your_health:update_health {value: 6}
execute if score @s ayh_advancements >= #lv3 ayh_advancements run return run advancement grant @s until advance_your_health:level3

# 2
execute if entity @s[advancements={advance_your_health:level2=true}] run return 1
execute if score @s ayh_advancements >= #lv2 ayh_advancements as @s run function advance_your_health:update_health {value: 4}
execute if score @s ayh_advancements >= #lv2 ayh_advancements run return run advancement grant @s until advance_your_health:level2

# 1
execute if entity @s[advancements={advance_your_health:level1=true}] run return 1
execute if score @s ayh_advancements >= #lv1 ayh_advancements as @s run function advance_your_health:update_health {value: 2}
execute if score @s ayh_advancements >= #lv1 ayh_advancements run return run advancement grant @s until advance_your_health:level1

# Grant root advancement if the player doesn't have it yet.
execute unless entity @s[advancements={advance_your_health:root=true}] run advancement grant @s only advance_your_health:root