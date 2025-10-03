# Sets the executor's score value to a unique identifier on the given scoreboard objective
execute unless score @s tpotion_test_id = @s tpotion_test_id store result score @s tpotion_test_id run scoreboard players add #total tpotion_test_id 1
tellraw @a [{text:"Assigned test ID #"},{score:{name:"@s",objective:"tpotion_test_id"}},{text:" to "},{selector:"@s"}]