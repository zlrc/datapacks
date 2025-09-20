"""Testing functions defined in util.py"""
from beet import run_beet
from pytest import raises
import util


def test_get_minecraft_version():
    with run_beet() as ctx:
        assert util.get_minecraft_version(ctx) == "1.21.5"
    with run_beet({"meta":{"mcversion":"1.20.1"}}) as ctx:
        assert util.get_minecraft_version(ctx) == "1.20.1"


def test_resource_location():
    Location = util.ResourceLocation
    rl = Location("minecraft:loot_table/blocks/dirt")

    assert rl.pack == "data"
    assert rl.namespace == "minecraft"
    assert rl.resource_type == "loot_table"
    assert rl.path == "blocks/dirt"

    # Aliases
    rl_string = str(rl)
    assert rl_string == "data/minecraft/loot_table/blocks/dirt"
    assert rl_string == str(Location("loot_table/blocks/dirt"))
    assert rl_string == str(Location(":loot_table/blocks/dirt"))
    assert rl_string == str(Location("data/minecraft:loot_table/blocks/dirt"))

    # Questionably valid path (validating this is out of ResourceLocation's scope)
    assert str(Location(":assets/tpotions/advancement/recall")) == "data/minecraft/assets/tpotions/advancement/recall"

    # Invalid Paths
    assert Location.validate_path("") == False
    assert Location.validate_path("loot_table / blocks / dirt") == False
    assert Location.validate_path("data/minecraft:::loot_table/////blocks//dirt") == False
    assert Location.validate_path("data:minecraft:loot_table:blocks/dirt") == False
    assert Location.validate_path(":loot_table/ABCDEFGHIJKLMNOPQRSTUVWXYZ") == False
    assert Location.validate_path(":LOOT_TABLE/blocks/dirt") == False

    with raises(ValueError, match='"minecraft/loot_table/blocks/dirt" is an invalid path.'):
        Location("minecraft/loot_table/blocks/dirt")
    
    with raises(ValueError, match='":minecraft/loot_table/blocks/dirt" is an invalid path.'):
        Location(":minecraft/loot_table/blocks/dirt")

    for i in "!@#$%^&()+=[]\\<>?',;~`":
        assert Location.validate_path(f":loot_table/blocks/d{i}rt") == False

    # Valid Paths
    assert Location.validate_path("dirt") == True
    assert Location.validate_path("blocks/dirt") == True
    assert Location.validate_path("loot_table/blocks/dirt") == True
    assert Location.validate_path(":loot_table/blocks/dirt") == True
    assert Location.validate_path("minecraft:loot_table/blocks/dirt") == True
    assert Location.validate_path("data/minecraft:loot_table/blocks/dirt") == True
    assert Location.validate_path("data/minecraft:loot_table/////blocks//dirt") == True
    assert Location.validate_path("data/minecraft/loot_table/blocks/dirt") == True
    assert Location.validate_path("tpotions:loot_table/blocks/dirt") == True
    assert Location.validate_path("tpotions:advancement/recall") == True
    assert Location.validate_path(":structure/0123456789_abcdefghijklmn/_-opqrstuvw.xyz") == True

    # Wildcards
    assert Location.validate_path("loot_table/blocks/*") == True
    assert Location.validate_path("loot_table/blocks/*dirt") == True
    assert Location.validate_path("loot_table/b*s/*dirt") == True
    assert Location.validate_path("*:structure/*") == True
    assert Location.validate_path("*:structure/**") == True

    # Resource type / registry wildcards are not allowed
    assert Location.validate_path("*/blocks/dirt") == False
    assert Location.validate_path("*:*") == False
    assert Location.validate_path("*:*/dirt") == False
    assert Location.validate_path("*:*/*dirt") == False
    assert Location.validate_path("*:*dirt/*dirt") == False
    assert Location.validate_path("*:*dirt") == False
    
    # Should wildcard matching the resource type ever be allowed in the future:
    # wildcard = Location("*:*")
    # assert str(wildcard) == "data/*/*/*"
    # assert wildcard.pack == "data"
    # assert wildcard.namespace == "*"
    # assert wildcard.resource_type == "*"
    # assert wildcard.path == "*"

    implicit_wildcard = Location("loot_table")
    assert str(implicit_wildcard) == "data/minecraft/loot_table/*"
    assert implicit_wildcard.pack == "data"
    assert implicit_wildcard.namespace == "minecraft"
    assert implicit_wildcard.resource_type == "loot_table"
    assert implicit_wildcard.path == "*"
