"""Testing functions defined in util/json.py"""
from beet import JsonFile
from contextlib import nullcontext as nc
from dataclasses import dataclass
from pytest import raises, mark
from typing import Any

from util import json


@dataclass(frozen=True)
class CaseArgs:
    target_path: str
    data: dict

@dataclass(frozen=True)
class _get(CaseArgs):
    expected_parent: Any
    expected_value: Any
    expected_key: Any

@dataclass(frozen=True)
class _set(CaseArgs):
    set_to: Any
    expected_data: Any

@dataclass(frozen=True)
class _del(CaseArgs):
    expected_data: Any
    expected_return: list[Any]


sample_dict = {
    "a": {
        "b": [2,4,6],
        "c": "foo",
        "d": {
            "e": [1],
            "f": [
                {"g":5},
                {"h":True, "i":False}
            ],
        },
        "D-n_d": {
            "f": "baz",
            "gg": {"f": 20}
        }
    },
    "j": "bar",
    "5": {"1+1": 3}
}


test_cases = [
    # Root
    _get("$", sample_dict, None, nc(sample_dict), None),

    _set("$", {"foo": "bar"}, {"bar": "baz"}, nc({"bar": "baz"})),

    _del("$.*", {"foo": "bar", "baz": {"bop": {"qux": "quo"}}}, nc({}), ["bar", {"bop": {"qux": "quo"}}]),
    
    # Top-level
    _get("a", sample_dict, sample_dict, nc(sample_dict["a"]), "a"),
    _get("'a'", sample_dict, sample_dict, nc(sample_dict["a"]), "a"),
    _get("'5'.'1+1'", sample_dict, {"1+1": 3}, nc(3), "1+1"),

    _set("foo", {"foo": "bar"}, [False, False], nc({"foo": [False, False]})),

    # Sub-level 1 using '.' operator
    _get("a.b[1]", sample_dict, [2,4,6], nc(4), 1),

    # Sub-level 1 using key
    _get("a['b']", sample_dict, sample_dict["a"], nc([2,4,6]), "b"),
    
    # String
    _get("a.c", sample_dict, sample_dict["a"], nc("foo"), "c"),

    _del("foo.bar", {"foo": {"bar": "baz"}}, nc({"foo": {}}), ["baz"]),
    
    # Sub-level 2
    _get("a.d.e[0]", sample_dict, sample_dict["a"]["d"]["e"], nc(1), 0),

    # Sub-level 3
    _get("a.d.f[1].h", sample_dict, sample_dict["a"]["d"]["f"][1], nc(True), "h"),

    # Mixed access methods
    _get("a['d'].f[1].i", sample_dict, sample_dict["a"]["d"]["f"][1], nc(False), "i"),

    _set("a['d'].e[0]", {"a": {"b": [2,4,6],"c": "foo","d": {"e": [1]}}}, 21, nc({"a": {"b": [2,4,6],"c": "foo","d": {"e": [21]}}})),

    _del("foo['bar']['baz'].qux", {"foo": {"bar": {"baz": {"qux": [{"foo":"bar"}, {"baz":"foo"}], "quo": 2}}}},
         nc({"foo": {"bar": {"baz": {"quo": 2}}}}), [[{"foo":"bar"}, {"baz":"foo"}]]),
    _del("foo['bar'].baz[2]", {"foo": {"bar": {"baz":[{"qux": 0}, 10, 11, 12]}}},
         nc({"foo": {"bar": {"baz":[{"qux": 0}, 10, 12]}}}), [11]),

    # Delete a whole list
    _del("a.b", {"a": {"b": [2,4,6,8], "c":[1,2,4]}}, nc({"a": {"c":[1,2,4]}}), [[2,4,6,8]]),

    # List Slicing
    _get("a.b[1:3]", sample_dict, [ab := sample_dict["a"]["b"], ab], nc([4, 6]), [1, 2]),
    _get("a.b[1:]", sample_dict, [ab, ab], nc([4, 6]), [1, 2]),
    _get("a.b[-2:]", sample_dict, [ab, ab], nc([4, 6]), [1, 2]),
    _get("a.b[:-1]", sample_dict, [ab, ab], nc([2, 4]), [0, 1]),

    _set("a.b[0:3]", {"a": {"b": [2,4,6]}}, 1, nc({"a": {"b": [1,1,1]}})),

    _del("foo[2:6]", {"foo": [10,9,8,7,6,5,4,3,2,1]}, raises(ValueError, match=r"(.*)unsupported"), [8,7,6,5]),
    _del("foo[0:2].key", {"foo": [{"key":0},{"key":1},{"key":2},{"key":3}]},
         nc({"foo": [{},{},{"key":2},{"key":3}]}), [0,1]),

    # Comma index (unsupported in jsonpath_ng v1.7.0)
    # https://github.com/h2non/jsonpath-ng/issues/169
    #_get("a.b[0,2]", sample_dict, [ab, ab], nc([2, 6]), [0, 2]),
    #_get("a.b[0, 2]", sample_dict, [ab, ab], nc([2, 6]), [0, 2]),
    #
    #_set("a.b[0,2]", {"a": {"b": [2,4,6]}}, 0, nc({"a": {"b": [0,4,0]}})),

    # Wildcard
    _get("a.*", sample_dict, [sample_dict["a"] for _ in sample_dict["a"]], nc([[2,4,6], "foo", sample_dict["a"]["d"], {"f":"baz","gg":{"f":20}}]), ["b", "c", "d", "D-n_d"]),
    _get("a.*.f", sample_dict, [sample_dict["a"]["d"], sample_dict["a"]["D-n_d"]], nc([[{"g":5}, {"h":True, "i":False}], "baz"]), ["f", "f"]),

    _set("foo.*", {"foo": {"bar": False, "baz": True}}, {"ba": "rt"}, nc({"foo": {"bar": {"ba": "rt"}, "baz": {"ba": "rt"}}})),
    _set("a..f", {"a": {"b":[2,4,6], "d":{"e":[1],"f":[0,1]}, "D-n_d": {"f": "baz", "g": {"f":20}}}}, "steve", 
         nc({"a": {"b":[2,4,6], "d":{"e":[1],"f":"steve"}, "D-n_d": {"f": "steve", "g": {"f":"steve"}}}})),
    
    _del("a.d.f[0].*", {"a": {"d": {"f": [{"g":5, "gg":[5]},{"h":True, "i":False}]}}}, 
         nc({"a": {"d": {"f": [{},{"h":True, "i":False}]}}}), [5,[5]]),
    _del("a.*.f", {"a": {"b": {"f": {"g":[]}}, "c":{"foo":"f", "f":"bar"}}}, nc({"a": {"b": {}, "c":{"foo":"f"}}}), [{"g":[]}, "bar"]),

    # Non-existent key
    _get("a.nothing", sample_dict, None, raises(KeyError, match="a.nothing"), None),
    _get("a['nobody']", sample_dict, None, raises(KeyError, match=r"a\['nobody'\]"), None),
    _get("minecraft", sample_dict, None, raises(KeyError, match="minecraft"), None),
    _get("a.b[3]", sample_dict, None, raises(KeyError, match=r"a.b\[3\]"), None),
    _get("$.aa", sample_dict, None, raises(KeyError, match=r"\$.aa"), None),

    _set("$.qux", {"foo": "bar"}, "quo", nc({"foo": "bar", "qux": "quo"})),
    _set("foo.bar.baz.qux", {}, "quo", nc({"foo": {"bar": {"baz": {"qux": "quo"}}}})),

    _del("baz", {"foo": "baz"}, nc({"foo": "baz"}), [None]),

    # Invalid key
    _get("a^b", sample_dict, None, raises(ValueError, match="Invalid path"), None),
    _get("a.d&f", sample_dict, None, raises(ValueError, match="Invalid path"), None),
    _get("'5'.1+1", sample_dict, None, raises(ValueError, match="Invalid path"), None),

    _set(")j", {"foo": "bar"}, {}, raises(ValueError, match="Invalid path")),

    _del("a#b", {"a": {"b": []}}, raises(ValueError, match="Invalid path"), []),
    _del("foo.#bar", {"foo": {"#bar": True}}, raises(ValueError, match="Invalid path"), []),
    _del("foo['#bar']", {"foo": {"#bar": True}}, nc({"foo": {}}), [True])
]

get_cases: list[_get] = [case for case in test_cases if isinstance(case, _get)]
set_cases: list[_set] = [case for case in test_cases if isinstance(case, _set)]
del_cases: list[_del] = [case for case in test_cases if isinstance(case, _del)]


@mark.parametrize("args", get_cases, ids=[case.target_path for case in get_cases])
def test_get(args: _get):
    obj = JsonFile(args.data)
    target_path, expected_parent, expected_key = args.target_path, args.expected_parent, args.expected_key

    with args.expected_value as expected_value:
        result = json.get_as_list(obj, target_path)
        multiple_results = len(result) > 1

        for parent, value, key in result:
            if multiple_results:
                assert parent == expected_parent.pop(0)
                assert value == expected_value.pop(0)
                assert key == expected_key.pop(0)
            else:
                assert parent == expected_parent
                assert value == expected_value
                assert key == expected_key


@mark.parametrize("args", set_cases, ids=[case.target_path for case in set_cases])
def test_set(args: _set):
    obj = JsonFile(args.data)
    target_path, set_to = args.target_path, args.set_to

    with args.expected_data as expected_data:
        json.set(obj, target_path, set_to)
        assert obj.data == expected_data


@mark.parametrize("args", del_cases, ids=[case.target_path for case in del_cases])
def test_delete(args: _del):
    obj = JsonFile(args.data)
    
    with args.expected_data as expected_data:
        return_value = json.delete(obj, args.target_path)
        
        if not isinstance(return_value, list):
            return_value = [return_value] # normalizes return_value to always be a list
        
        assert obj.data == expected_data

        if return_value == [None]:
            assert args.expected_return == [None]
            return

        assert all(isinstance(i, json.JsonGetResult) for i in return_value)
        assert [r.value for r in return_value] == args.expected_return


@mark.parametrize(
        "target_path, value, data, expected",
        [
            ("foo", "baz", {}, {"foo":["baz"]}),
            ("foo", "baz", {"foo": ['bar']}, {"foo": ['bar', 'baz']}),
            ("foo", {"bar":"foo"}, {"foo": [{"bar":"baz"}, {"bar":"bart"}]}, {"foo": [{"bar":"baz"}, {"bar":"bart"}, {"bar":"foo"}]}),
            ("foo[*].qux", False, {"foo": [{"bar":"baz"}, {"bar":"bart"}]}, {"foo": [{"bar":"baz", "qux": [False]}, {"bar":"bart", "qux": [False]}]}),
            ("foo[*].bar", 21, {"foo": [{"bar":22},{"bar":[20]},{"bar":True}]}, {"foo": [{"bar":22},{"bar":[20, 21]},{"bar":True}]}),
            ("*.baz", -1, {"foo":{"bar": {}},"qux": {"quo": {"foo": "bar"}}}, {"foo":{"bar":{},"baz":[-1]},"qux": {"quo": {"foo": "bar"},"baz":[-1]}})
        ]
)
def test_append(target_path: str, value: Any, data: dict, expected: dict):
    actual = JsonFile(data)
    json.append(actual, target_path, value)
    assert actual.data == expected


@mark.parametrize(
        "target_path, value, data, expected",
        [
            ("foo", "baz", {}, {"foo":["baz"]}),
            ("foo", "baz", {"foo": ['bar']}, {"foo": ['baz', 'bar']}),
            ("foo", {"bar":"foo"}, {"foo": [{"bar":"baz"}, {"bar":"bart"}]}, {"foo": [{"bar":"foo"}, {"bar":"baz"}, {"bar":"bart"}]}),
            ("foo[*].qux", False, {"foo": [{"bar":"baz"}, {"bar":"bart"}]}, {"foo": [{"bar":"baz", "qux": [False]}, {"bar":"bart", "qux": [False]}]}),
            ("foo[*].bar", 21, {"foo": [{"bar":22},{"bar":[20]},{"bar":True}]}, {"foo": [{"bar":22},{"bar":[21, 20]},{"bar":True}]}),
            ("*.baz", -1, {"foo":{"bar": {}},"qux": {"quo": {"foo": "bar"}}}, {"foo":{"bar":{},"baz":[-1]},"qux": {"quo": {"foo": "bar"},"baz":[-1]}})
        ]
)
def test_prepend(target_path: str, value: Any, data: dict, expected: dict):
    actual = JsonFile(data)
    json.prepend(actual, target_path, value)
    assert actual.data == expected


@mark.parametrize(
        "target_path, value, index, data, expected",
        [
            ("foo", "baz", 8, {}, {"foo":["baz"]}),
            ("foo", "baz", 2, {"foo": ['bar', 'bat', 'qux']}, {"foo": ['bar', 'bat', 'baz', 'qux']}),
            ("foo", "baz", -2, {"foo": ['bar', 'bat', 'qux']}, {"foo": ['bar', "baz", 'bat', 'qux']}),
            ("bar", "foo", 0, {"bar": 0}, {"bar": 0}),
            ("foo.bar['baz'][:-2].qux[2:5]", "quo", 1, 
             {"foo":{"bar":{"baz":[{"qux":[[],[],[],[],[],[],[]]},{"qux":[0,1,[2],[3],["a","b","c"],5]},0,0]}}},
             {"foo":{"bar":{"baz":[{"qux":[[],[],["quo"],["quo"],["quo"],[],[]]},{"qux":[0,1,[2,"quo"],[3,"quo"],["a","quo","b","c"],5]},0,0]}}})
        ]
)
def test_insert(target_path: str, value: Any, index: int, data: dict, expected: dict):
    actual = JsonFile(data)
    json.insert(actual, target_path, index, value)
    assert actual.data == expected


def test_merge():
    target = {
        "string": "str",
        "number": 5000,
        "bool": True,
        "null": None,
        "list": ["foo","bar","qux"],
        "dictionary": {
            "list": ["a","b","c"],
            "True": False,
            "one": 2,
            "foo": "bar"
        },
    }
    source = {
        "number": 100,
        "number2": 3,
        "list": [],
        "dictionary": {
            "foo": "qux",
            "list": ["d","e","f"],
            "True": True,
            "two": [{"2": 2}, {"too": "too"}],
            "d": {},
            "null": None
        }
    }
    expected = {
        "string": "str",
        "number": 100,
        "number2": 3,
        "bool": True,
        "null": None,
        "list": ["foo","bar","qux"],
        "dictionary": {
            "foo": "qux",
            "list": ["a","b","c","d","e","f"],
            "True": True,
            "one": 2,
            "two": [{"2": 2}, {"too": "too"}],
            "d": {},
            "null": None
        }
    }
    
    # Merge whole dictionaries from root
    obj = JsonFile(target)
    json.merge(obj, "$", source)
    assert obj.data == expected

    # Merge with a key that doesn't exist
    obj2 = JsonFile({"foo": "bar"})
    json.merge(obj2, "qux", {"baz": "bar"})
    assert obj2.data == {"foo": "bar", "qux": {"baz": "bar"}}

    # Attempt to merge a dictionary with a string literal
    obj3 = JsonFile({"foo": "bar"})
    with raises(ValueError):
        json.merge(obj3, "$", "bar?")


def test_replace():
    # Not testing extensively since it's just an alias for json.set() at the moment
    obj = JsonFile({"foo":{"bar":{"baz":"bart"}}})
    json.replace(obj, "foo.bar.baz", "qux")
    assert obj.data == {"foo":{"bar":{"baz":"qux"}}}


def test_remove():
    # Not testing extensively since it's just an alias for json.delete() at the moment
    obj = JsonFile({"foo":{"bar":{"baz":"bart"}}})
    json.remove(obj, "foo.bar")
    assert obj.data == {"foo":{}}
