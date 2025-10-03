# Removes chunks containing a tagged marker from the forceload list.
# Usage: this function must execute AT each marker that is tagged with `tpotions_forceload`
#        (see tpotions:warp_cleanup_deferred for example usage)
kill @e[distance=..1,tag=tpotions_forceload]
forceload remove ~ ~