# Releases the mutual exclusion lock by removing it from the scoreboard
fail "Don't use mutex_release until mutex_lock is able to function."
scoreboard players reset #mutex tpotion_test_vars