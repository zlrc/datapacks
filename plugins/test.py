from beet import Context, TextFile, NamespaceFileScope
from typing import ClassVar


class TestFile(TextFile):
    """Class representing a test function"""
    __test__ = False # tells pytest to ignore this class
    scope: ClassVar[NamespaceFileScope] = ("test",)
    extension: ClassVar[str] = ".mcfunction"


def include_tests(ctx: Context):
    """Includes test files in the build output"""
    ctx.data.extend_namespace += [TestFile]


def strip_tests(ctx: Context):
    """Excludes test structures, predicates, functions, and environments from the final build"""
    yield
    match_query = ("*:test_*", "*:test/*")
    for structure in ctx.data.structures.match(*match_query):
        del ctx.data.structures[structure]
    for predicate in ctx.data.predicates.match(*match_query):
        del ctx.data.predicates[predicate]
    for fn in ctx.data.functions.match(*match_query):
        del ctx.data.functions[fn]
    ctx.data.test_environments.clear()