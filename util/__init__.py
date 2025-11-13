"""Helper Functions"""
import base64
import logging
import subprocess
import sys
from beet import Context, Pack
from beet.core.utils import SupportedFormats
from re import fullmatch
from typing import Any, Literal, NamedTuple, Optional, TypeVar, ValuesView

_Pack = TypeVar('_Pack', bound=Pack)

logger = logging.getLogger(__name__)

class ResourceLocation:
    """Representation of a path for a specific resource"""
    pack: Literal['data', 'assets'] = "data"
    namespace: str # e.g. minecraft
    resource_type: str # e.g. loot_table, advancement...
    path: str # e.g. blocks/dirt
    
    @classmethod
    def validate_path(cls, path: str) -> bool:
        """Returns False if the path's syntax is invalid, and True otherwise"""
        try:
            cls(path)
        except:
            return False
        return True
    
    @staticmethod
    def _validate(token: str, allow_wildcard: bool = True) -> str:
        """
        Raises an error if the token contains illegal syntax or characters

        If the token has no issues, the function will return the string unaltered.
        """
        assert len(token) > 0, "Token is an empty string (not allowed)"
        if fullmatch(r'^[a-z0-9_\-\.\*]+$', token):
            if allow_wildcard or not '*' in token:
                return token
        raise ValueError(f'"{token}" contains illegal characters. Only numbers, lowercase letters, and these characters are allowed: _-.{allow_wildcard * '*'}')

    def __init__(self, path: str):
        validate = self._validate
        split = [token for token in path.replace(':','/',1).split('/') if token]
        
        assert len(split) > 0, f'Invalid or empty path: "{path}"'

        if path.startswith(':') or not ':' in path:
            self.namespace = "minecraft"
        elif validate(split[0]) in ('data', 'assets'):
            self.pack = split.pop(0) # type: ignore
        
        # If the default namespace hasn't been inferred above, then assume the next token is the namespace
        if not hasattr(self,"namespace"):
            self.namespace = validate(split.pop(0))
        
        self.resource_type = validate(split.pop(0), False)
        self.path = '/'.join([validate(t) for t in split[0:]])
        
        if self.path == '':
            self.path = '*'
        if self.resource_type == "minecraft":
            raise ValueError(f'"{path}" is an invalid path. Either omit "minecraft/", or change it to "minecraft:"')

    def __str__(self) -> str:
        return f"{self.pack}/{self.namespace}/{self.resource_type}/{self.path}"


class dotdict(dict):
    """
    A dictionary that supports dot.notation  
    
    References:    
    * https://stackoverflow.com/a/23689767
    * https://gist.github.com/miku/dc6d06ed894bc23dfd5a364b7def5ed8
    """
    __setattr__ = dict.__setitem__
    __delattr__ = dict.__delitem__

    def __getattr__(self, key: Any):
        try:
            return self.__getitem__(key)
        except KeyError:
            raise AttributeError(key)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        def _traverse(parent: Any, value: Any, key: Any):
            if isinstance(value, dict):
                parent[key] = dotdict(value)
            elif isinstance(value, list):
                for i, v in enumerate(value):
                    _traverse(value, v, i)

        for k, v in self.items():
            _traverse(self, v, k)


class MinecraftVersion(NamedTuple):
    major: int
    minor: int
    def __str__(self):
        return f"1.{self.major}{'.' + str(self.minor) if self.minor > 0 else ''}"

V = MinecraftVersion

DATA_FORMATS = {
    (48,0): [V(21,0), V(21,1)],
    (57,0): [V(21,2), V(21,3)],
    (61,0): [V(21,4)],
    (71,0): [V(21,5)],
    (80,0): [V(21,6)],
    (81,0): [V(21,7), V(21,8)],
    (88,0): [V(21,9)]
}


def get_supported_formats_range(supported_formats: SupportedFormats) -> tuple[tuple[int,int], tuple[int,int]]:
    """
    Parses a pack's supported formats and returns the minimum and maximum versions as a tuple in the form:  
    (min_major, min_minor), (max_major, max_minor)
    """
    min_format: tuple[int, int]
    max_format: tuple[int, int]
    match supported_formats: # figure out which data type supported_formats is
        case int():
            min_format = (supported_formats, 0)
            max_format = (supported_formats, 0)
        case list():
            min_format = (supported_formats[0], 0)
            max_format = (supported_formats[-1], 0)
        case _: # FormatsRangeDict
            min_format = (supported_formats['min_inclusive'], 0)
            max_format = (supported_formats['max_inclusive'], 0)
    return min_format, max_format


def get_minecraft_version(
        ctx: Context, 
        as_range: bool = False, 
        overlay_name: Optional[str] = None
        ) -> str:
    """
    Returns a pack's supported Minecraft version(s) as a string.
    If `as_range` is False, the function will only return the minimum supported version.
    """
    if overlay_name:
        supported_formats = ctx.data.overlays[overlay_name].supported_formats
    else:
        supported_formats = ctx.data.supported_formats or ctx.data.pack_format
    
    if not supported_formats:
        logger.warning(f"No supported formats were specified, assuming version is {ctx.minecraft_version}")
        return ctx.minecraft_version
    
    # Parse the min and max format versions
    min_format, max_format = get_supported_formats_range(supported_formats)

    # Query the formats registry
    mc_min: Optional[MinecraftVersion] = None
    mc_max: Optional[MinecraftVersion] = None
    if min_format in DATA_FORMATS:
        mc_min = DATA_FORMATS[min_format][0]
    if max_format in DATA_FORMATS:
        mc_max = DATA_FORMATS[max_format][-1]

    # If not in the registry, round up to the nearest version
    def compare(prev: tuple, format: tuple, curr: tuple) -> tuple | None:
        if prev < format < curr:
            return curr
        if format < prev:
            return prev
        return None

    prev: Optional[tuple[int, int]] = None
    for pack_format in DATA_FORMATS.keys():
        if mc_min and mc_max:
            break
        if not prev:
            prev = pack_format
        if not mc_min and (result := compare(prev, min_format, pack_format)):
            mc_min = DATA_FORMATS[result][0]
            logger.warning(f"Pack format '{min_format}' has been rounded up to '{result}', as it could not be recognized.")
        if not mc_max and (result := compare(prev, max_format, pack_format)):
            mc_max = DATA_FORMATS[result][-1]
            logger.warning(f"Pack format '{max_format}' has been rounded up to '{result}', as it could not be recognized.")
        prev = pack_format
        
    # Throw an error if the minimum supported version could not be determined or approximated
    if not mc_min:
        raise ValueError(f"Pack has invalid minimum version: '{min_format}'")
    
    # Return standalone version if either as_range is false, or the min and max formats are identical
    if (not as_range) or (mc_min == mc_max):
        return str(mc_min)
    
    # If the maximum format exceeds past the maximum in the registry, the range becomes "min+"
    if not mc_max:
        return f"{mc_min}+"
    
    # Otherwise, we can just return a range if the runtime made it this far
    return f"{mc_min}-{mc_max}"


def get_commit_hash() -> str:
    """Returns the short hash of the current git commit"""
    if "pytest" in sys.modules:
        return "fffffff"
    return subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD']).decode('ascii').strip()


def get_overlays(pack: _Pack) -> ValuesView[_Pack]:
    """
    Returns all the overlays in a pack.  
    Syntactic sugar for `ctx.data.overlays.values()` and `ctx.assets.overlays.values()`.
    """
    if not pack.overlays:
        return {}.values()
    return pack.overlays.values()


def is_base64(s: str) -> bool:
    """Returns whether a string is a base64 encoding"""
    try:
        s_bytes = bytes(s, 'ascii')
        return base64.b64encode(base64.b64decode(s_bytes)) == s_bytes
    except:
        return False