"""Functions for traversing and modifying beet JSON files"""
import logging

from beet import JsonFile
from jsonpath_ng import jsonpath as jp, parse
from jsonpath_ng.exceptions import JSONPathError
from typing import Any, Callable, List, NamedTuple

logger = logging.getLogger(__name__)

class JsonGetResult(NamedTuple):
    parent: dict | list | None
    value: Any
    key: str | None


def get(obj: JsonFile, path: str) -> JsonGetResult | List[JsonGetResult]:
    try:
        query: jp.This = parse(path)
        query_parents: jp.This = parse(path + ".`parent`")
        find: Callable[[jp.This], List[jp.DatumInContext]] = lambda expr: [match for match in expr.find(obj.data)]
        parents, results = find(query_parents), find(query)
    except Exception as err:
        raise ValueError(f"Invalid path {repr(path)}, {err}")

    # Parsing functions for handling varied result values
    _parent: Callable[[jp.DatumInContext], dict|list|None] = lambda parent: parent.value if isinstance(parent, jp.DatumInContext) else None
    _path: Callable[[Any], str|int|None] = lambda path: None if isinstance(path, jp.Root) else path.index if isinstance(path, jp.Index) else str(path)

    if len(results) == 0:
        raise KeyError(path)
    
    if len(results) == 1:
        result = results[0]
        return JsonGetResult(_parent(parents[0]), result.value, _path(result.path))
    
    return [JsonGetResult(_parent(p), r.value, _path(r.path)) for p, r in zip(parents, results)]


def get_as_list(obj: JsonFile, path: str) -> List[JsonGetResult]:
    """Normalizes the output of get() to always return a list, even if only one result were found"""
    if isinstance(g := get(obj, path), list):
        return g
    return [g]


def set(obj: JsonFile, path: str, value: Any):
    if path == "$":
        obj.data = value
        return
    
    try:
        query: jp.This = parse(path)
        query.update_or_create(obj.data, value)
    except JSONPathError as err:
        raise ValueError(f"Invalid path {repr(path)}, {err}")


def delete(obj: JsonFile, path: str) -> Any:
    if path == "$":
        raise ValueError("JSON root cannot be deleted. Try '$.*' instead")

    try:
        deleted = get(obj, path)
    except KeyError as err:
        logger.debug(f"delete({obj.__class__.__name__}(...), '{path}') - Nothing to delete at this path: {err}")
        return None
    
    query: jp.This = parse(path)

    # jsonpath doesn't seem to parse the end index on slices of integer lists, so disallow slices for now
    # (e.g. filtering [1,2,3,4,5,6][1:4] would result in [1] instead of [1,5,6])
    if isinstance(query, jp.Child) and isinstance(query.right, jp.Slice):
        raise ValueError("List slices are currently unsupported")
    
    query.filter(lambda _: True, obj.data)
    
    return deleted


def append(obj: JsonFile, path: str, value: Any):
    """
    Appends value to the end of a list at the given path.
    If no existing value is present, then a new list will be instantiated at this path
    """
    try:
        results = get_as_list(obj, path)
    except KeyError:
        set(obj, path, [value])
        return
    
    for _, target, _ in results:
        if isinstance(target, list):
            target.append(value)


def prepend(obj: JsonFile, path: str, value: Any):
    """
    Inserts value to the beginning of a list at the given path.  
    If no existing value is present, then a new list will be instantiated at this path
    """
    try:
        results = get_as_list(obj, path)
    except KeyError:
        set(obj, path, [value])
        return
    for _, target, _ in results:
        if isinstance(target, list):
            target.insert(0, value)


def insert(obj: JsonFile, path: str, index: int, value: Any):
    """Inserts value before path[index] of a JSON-like object (path target *must* be a list)"""
    try:
        results = get_as_list(obj, path)
    except KeyError:
        set(obj, path, [value])
        return
    for _, target, _ in results:
        if isinstance(target, list):
            target.insert(index, value)


def merge(obj: JsonFile, path: str, value: Any):
    """
    Merges value into the target path location using the following rules:

    * *Iff* both the target and the source are lists, the source's values are appended to the target.

    * *Iff* both the target and the source are dictionaries, key-value pairs the from source will be added to 
    the target if they do not exist already. Otherwise, conflicting keys will be recursively merged.

    * If neither the above two conditions are met, then source replaces the target.

    Reference: https://docs.smithed.dev/weld/merging/rule/#merge
    """
    try:
        results = get_as_list(obj, path)
    except KeyError:
        replace(obj, path, value)
        return
    
    def _merge(parent: dict | list | None, target: Any, source: Any, key: Any):
        # Case 1: Both are lists
        if isinstance(target, list) and isinstance(source, list):
            target.extend(source)
        # Case 2: Both are dictionaries
        elif isinstance(target, dict) and isinstance(source, dict):
            for source_key, source_value in source.items():
                if source_key in target: # key exists in both dictionaries
                    _merge(target, target[source_key], source_value, source_key)
                else: # key doesn't exist in target dictionary (set it to the source's value)
                    target[source_key] = source_value
        # Case 3: None of the above; source replaces target
        elif parent and key:
            parent[key] = source
        # Case 4: Root element is being replaced by a non-dictionary (not allowed)
        else:
            raise ValueError(f"target = {target}\nvalue = {repr(source)}\n\nTarget is the root element. " + \
                             "It can only be merged with other dictionaries. Try using `replace` instead.")

    for parent, target, key in results:
        _merge(parent, target, value, key)


def replace(obj: JsonFile, path: str, value: Any):
    """Replaces the value at path with a new value, or instantiates path with the value if one doesn't already exist"""
    set(obj, path, value)


def remove(obj: JsonFile, path: str):
    """Removes the target location from a JSON-like object"""
    delete(obj, path)
