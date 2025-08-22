# For parallel computing. Waits until the mutual exclusion lock is available before taking it.
fail "mutex_lock does not work as its own function yet. Please call the commands directly inside your test, instead."

# Wait until the #mutex score no longer exists (is deleted)
await not score #mutex tpotion_test_vars = #mutex tpotion_test_vars

# Set the #mutex score to claim it
scoreboard players set #mutex tpotion_test_vars 1