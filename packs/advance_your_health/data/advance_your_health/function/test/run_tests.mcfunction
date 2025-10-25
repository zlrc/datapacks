# Reset everything first
function advance_your_health:test/reset

# Test 0 (Control)
execute if function advance_your_health:test/test0 run return run tellraw @s {"text":"[✖] Test 0: Failed!", "color":"#ff0000", "bold":true}

# Test 1
execute unless function advance_your_health:test/test1 run return run tellraw @s {"text":"[✖] Test 1: Failed!", "color":"#ff0000", "bold":true}

# Test 2
execute unless function advance_your_health:test/test2 run return run tellraw @s {"text":"[✖] Test 2: Failed!", "color":"#ff0000", "bold":true}

# Test 3
execute unless function advance_your_health:test/test3 run return run tellraw @s {"text":"[✖] Test 3: Failed!", "color":"#ff0000", "bold":true}

# If execution made it all the way here, then all the tests passed.
tellraw @s {"text":"[✔] All tests have passed!", "color":"#00ff00", "bold":true}

# Clean-up
function advance_your_health:test/reset