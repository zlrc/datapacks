from __future__ import annotations

import re
from beet import (
    Context,
    DataPack,
    FileDeserialize,
    JsonFile,
    JsonFileBase,
    NamespaceFileScope,
    PackQuery
)
from beet.contrib.vanilla import Vanilla
from enum import StrEnum
from logging import getLogger
from typing import Any, ClassVar, Dict, Literal, Optional, cast
from pydantic import BaseModel, RootModel, model_validator

from util import json, get_minecraft_version, dotdict, ResourceLocation

logger = getLogger(__name__)


class SmithedEntry(BaseModel):
    """
    Represents a `__smithed__` JSON element  

    Reference: https://docs.smithed.dev/weld/merging/
    """
    class RuleType(StrEnum):
        append = "append"
        prepend = "prepend"
        insert = "insert"
        merge = "merge"
        replace_ = "replace"
        remove = "remove"

    class Rule(BaseModel):
        type: SmithedEntry.RuleType
        target: str
        index: Optional[int]
        conditions: Optional[list[SmithedEntry.Condition]]
        priority: Optional[SmithedEntry.Priority]
        source: Optional[SmithedEntry.Source]

        @model_validator(mode='before')
        @classmethod
        def check_conditional_reqs(cls, data: Any) -> Any:
            if isinstance(data, dict):
                if not "type" in data:
                    return data
                if data["type"] == "remove":
                    return data
                if data["type"] == "insert" and not "index" in data:
                    raise ValueError("Missing key: 'index'")
                if not "source" in data:
                    raise ValueError("Missing key: 'source'")
            return data

    class Source(BaseModel):
        type: Optional[Literal["reference","value"]]
        path: Optional[str]
        value: Optional[Any]

        @model_validator(mode='before')
        @classmethod
        def check_conditional_reqs(cls, data: Any) -> Any:
            if isinstance(data, dict):
                if (not "type" in data) or (data["type"] == "value"):
                    if not "value" in data:
                        raise ValueError("Missing required key 'value' for value source type")
                elif data["type"] == "reference":
                    if not "path" in data:
                        raise ValueError("Missing required key 'path' for reference source type")
            return data

    class Priority(BaseModel):
        stage: Optional[Literal["early","standard","late"]]
        before: Optional[str | list[str]]
        after: Optional[str | list[str]]

    class Condition(BaseModel):
        type: Literal["pack_check","inverted"]
        id: Optional[str]
        condition: Optional[SmithedEntry.Condition]

        @model_validator(mode='before')
        @classmethod
        def check_conditional_reqs(cls, data: Any) -> Any:
            if isinstance(data, dict):
                if not "type" in data:
                    return data
                if data["type"] == "pack_check" and not "id" in data:
                    raise ValueError("Missing required key 'id' for pack_check condition")
                if data["type"] == "inverted" and not "condition" in data:
                    raise ValueError("Missing key 'condition' for inverted condition")
            return data
    
    id: Optional[str]
    version: Optional[int]
    override: Optional[bool]
    rules: list[Rule]

#SmithedEntry.Rule.model_rebuild()
#SmithedEntry.Condition.model_rebuild()
#SmithedEntry.model_rebuild()

class Override(RootModel):
    root: Dict[str, SmithedEntry]

class OverrideFile(JsonFileBase[Override]):
    """Class representing a custom override filetype"""
    scope: ClassVar[NamespaceFileScope] = ("override",)
    extension: ClassVar[str] = ".json"
    data: ClassVar[FileDeserialize[Override]] = FileDeserialize()
    model = Override # tells beet to parse this file using the Override data model


def load_override_files(ctx: Context):
    ctx.data.extend_namespace += [OverrideFile]
    yield
    ctx.data[OverrideFile].clear()


def beet_default(ctx: Context):
    ctx.require(load_override_files)
    yield

    logger.info("Searching for overrides...")

    if ctx.data.overlays:
        for d in ctx.data.overlays.values():
            if not d[OverrideFile]:
                continue
            process_overrides(ctx, d, True)
    
    if not ctx.data[OverrideFile]:
        logger.warning(f"No override files were found! Place them under 'data/{ctx.project_id}/override/'")
        return # no override files present
    
    process_overrides(ctx, ctx.data)


def apply_rule(rule: SmithedEntry.Rule, target: JsonFile):
    # Quick check to see if rule.target has any wildcard-like expressions. If so, throw a warning.
    if bool(re.search(r"(\[(-?\d*[:,])+(-?\d)*\])+|[*]+|(\.\.+)", rule.target)):
        logger.warning(f"Rule target path {repr(rule.target)} may affect multiple values. Will attempt to " + \
                       "process the rule, but bare in mind tools like weld might not support such syntax.")

    RuleType = SmithedEntry.RuleType
    match rule.type:
        case RuleType.append:
            json.append(target, rule.target, rule.source.value) # pyright: ignore[reportOptionalMemberAccess]
        case RuleType.prepend:
            json.prepend(target, rule.target, rule.source.value) # pyright: ignore[reportOptionalMemberAccess]
        case RuleType.insert:
            json.insert(target, rule.target, rule.index, rule.source.value) # pyright: ignore[reportArgumentType, reportOptionalMemberAccess]
        case RuleType.merge:
            json.merge(target, rule.target, rule.source.value) # pyright: ignore[reportOptionalMemberAccess]
        case RuleType.replace_:
            json.replace(target, rule.target, rule.source.value) # pyright: ignore[reportOptionalMemberAccess]
        case RuleType.remove:
            json.remove(target, rule.target)


def create_override(resource: JsonFile, override: SmithedEntry) -> JsonFile:
    """Outputs a copy of `resource` with the override applied"""
    output: JsonFile = resource.copy()
    override = dotdict(override) # type: ignore # HACK: enables dot notation until I can get beet to use the v2 pydantic models
    
    for rule in override.rules:
        rule = cast(dotdict, rule) # HACK: see above
        if "source" in rule:
            if "type" in rule.source and rule.source.type != "value":
                continue # skip rules with non-value source types
            if not "value" in rule.source:
                continue # skip rules without source values
        if "conditions" in rule:
            continue # skip if the rule has conditions

        # Apply the rule
        apply_rule(rule, output) # type: ignore # HACK: see above

    # Insert the override definition as the "__smithed__" element
    output.data["__smithed__"] = override.model_dump() if isinstance(override, BaseModel) else override # HACK: see above
    return output


def process_overrides(ctx: Context, data: DataPack, overlay: bool = False):
    if overlay:
        logger.warning(f"Overrides detected in overlay {repr(data.path)}. Overlays are currently unsupported and will be ignored.")
        return
    
    mcversion = get_minecraft_version(ctx)
    vanilla = ctx.inject(Vanilla)
    vanilla.minecraft_version = mcversion

    modified_files = {}
    num_overrides = 0
    
    # Verify that the correct minecraft version was downloaded
    assert vanilla.releases[mcversion].info.data["id"] == mcversion, \
        f"{vanilla.releases[mcversion].info.data["id"]} != {mcversion}"

    # Find and process each json file under data/namespace/override/
    root : Dict[str, SmithedEntry]
    for root in [file.data for file in data[OverrideFile].values()]: # type: ignore # HACK? until pydantic works
        for id, override in root.items(): # goes through the file and processes each entry
            logger.info("Processing override: '%s'", id)
            
            rl = ResourceLocation(id)
            
            if rl.namespace != "minecraft":
                raise NotImplementedError("Overrides of non-vanilla files are currently unsupported")
            
            # Apply the override to every matching resource
            query = PackQuery([vanilla.data])(".json", match={rl.resource_type: f"{rl.namespace}:{rl.path}"})
            match_results = next(iter(query.values()), {}).keys() # hacky one-liner that turns "{NamespaceFile: (str, File): (DataPack, str)}" into "[(str, File)]"
            key: str; vanilla_resource: JsonFile
            for key, vanilla_resource in match_results: # type: ignore
                data[key] = create_override(vanilla_resource, override) # type: ignore # override replaces existing files and previous overrides
                modified_files[key] = True
            
            if len(match_results) == 0:
                logger.warning(f"No matches found for '{rl}', skipping...")
            else:
                num_overrides += 1
    
    plural = lambda number: 's' * bool(number)
    num_new_files = len(modified_files.keys())
    logger.info(f"Finished applying {num_overrides} override definition{plural(num_overrides)} " + \
                f"to generate {num_new_files} file{plural(num_overrides)}")
    