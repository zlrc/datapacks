# Delete the scoreboard objective.
scoreboard players reset * ayh_advancements
scoreboard objectives remove ayh_advancements

# Revoke all advancements
advancement revoke @a from advance_your_health:root

# Uninstall Message
tellraw @s [{"text":"Advance Your Health! ", "bold":true, "color":"red"}, {"text":"has successfully uninstalled. It can now be cleanly removed from the datapack folder. If the datapack is not removed, it will reinstall on the next reload.", "color":"white", "bold":false}]

# (Optional) Reset everyone's max health back to 10 hearts.
tellraw @s {"text":"Click here to remove every online player's bonus hearts.", "underlined":true, "clickEvent":{"action":"run_command", "value":"/execute as @a run attribute @s minecraft:generic.max_health modifier remove advance_your_health:hearts"}, "hoverEvent":{"action":"show_text", "contents":"/execute as @a run attribute @s minecraft:generic.max_health modifier remove advance_your_health:hearts"}}