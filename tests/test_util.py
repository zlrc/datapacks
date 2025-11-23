"""Testing functions defined in util.py"""
from beet import run_beet
from pytest import raises, mark
import util


def id_get_minecraft_version(value):
    """Generates test ID for test_get_minecraft_version"""
    if isinstance(value, (tuple,)):
        if len(value) > 0 and value[0]:
            return "range"
        else:
            return "solo"

@mark.parametrize(
        # args: as_range, overlay_name
        "config, args, expected",
        [
            ({}, (), "1.21.9"),
            ({"data_pack": {"pack_format": 61}}, (), "1.21.4"),
            ({"data_pack": {"pack_format": 61, "min_format": 48, "max_format": 81}}, (), "1.21.4"),
            ({"data_pack": {"supported_formats": {"min_inclusive": 71,"max_inclusive": 81}, "min_format": 48, "max_format": 60}}, (), "1.21.5"),
            ({"data_pack": {"min_format": 71, "max_format": 81}}, (), "1.21.5"),
            ({"data_pack": {"min_format": 88, "max_format": 88}}, (), "1.21.9"),
            ({"data_pack": {"min_format": 88, "max_format": 88}}, (True,), "1.21.9-1.21.10"),
            (c1 := {"data_pack": {"pack_format": 71,"supported_formats": {"min_inclusive": 71,"max_inclusive": 81}}}, (), "1.21.5"),
            (c2 := {"data_pack": {"pack_format": 71,"supported_formats": [71, 81]}}, (), "1.21.5"),
            (c1, (True,), "1.21.5-1.21.8"),
            (c2, (True,), "1.21.5-1.21.8"),
            (c3 := {"data_pack": {"pack_format": 48,"supported_formats": [48, 81],
                    "overlays": [
                        {"directory": "a", "formats": {"min_inclusive": 57,"max_inclusive": 57}}, 
                        {"directory": "b", "formats": {"min_inclusive": 57,"max_inclusive": 81}}, 
                        {"directory": "c", "formats": {"min_inclusive": 61,"max_inclusive": 80}},
                        {"directory": "d", "formats": {"min_inclusive": 80,"max_inclusive": 81}},
                        {"directory": "e", "formats": {"min_inclusive": 80,"max_inclusive": 80}},
                        {"directory": "f", "formats": {"min_inclusive": 81,"max_inclusive": 999}},
                        {"directory": "g", "formats": {"min_inclusive": 72,"max_inclusive": 81}},
                        {"directory": "h", "formats": {"min_inclusive": 71,"max_inclusive": 75}},
                        {"directory": "i", "formats": {"min_inclusive": 1,"max_inclusive": 999}}]}}, 
                    (False,), "1.21"),
            (c3, (True,), "1.21-1.21.8"),
            (c3, (True, "a"), "1.21.2-1.21.3"),
            (c3, (True, "b"), "1.21.2-1.21.8"),
            (c3, (True, "c"), "1.21.4-1.21.6"),
            (c3, (True, "d"), "1.21.6-1.21.8"),
            (c3, (True, "e"), "1.21.6"),
            (c3, (True, "f"), "1.21.7+"),
            (c3, (True, "g"), "1.21.6-1.21.8"),
            (c3, (True, "h"), "1.21.5-1.21.6"),
            (c3, (True, "i"), "1.21+"),
            (c3, (False, "a"), "1.21.2"),
            (c3, (False, "b"), "1.21.2"),
            (c3, (False, "c"), "1.21.4"),
            (c3, (False, "d"), "1.21.6"),
            (c3, (False, "e"), "1.21.6"),
            (c3, (False, "f"), "1.21.7"),
            (c3, (False, "g"), "1.21.6"),
            (c3, (False, "h"), "1.21.5"),
            (c3, (False, "i"), "1.21")
        ],
        ids=id_get_minecraft_version
)
def test_get_minecraft_version(config: dict, args: tuple[bool, str|None], expected: str):
    with run_beet(config) as ctx:
        assert util.get_minecraft_version(ctx, *args) == expected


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


def test_is_base64():
    assert util.is_base64("YQ==")
    assert util.is_base64("bG9yZW0gaXBzdW0=")

    assert not util.is_base64("YQ")
    assert not util.is_base64("YQ?==")
    assert not util.is_base64("==")
    assert not util.is_base64("lorem ipsum")
    assert not util.is_base64(5) # type: ignore