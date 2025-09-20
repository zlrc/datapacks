"""Helper Functions"""
from beet import Context
from re import fullmatch
from typing import Any, Literal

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


def get_minecraft_version(ctx : Context) -> str:
    """Returns a pack's supported Minecraft version(s) as a string"""
    return ctx.meta["mcversion"] if "mcversion" in ctx.meta else ctx.minecraft_version