from logging import getLogger
from pathlib import Path

from beet import Context, PluginOptions
from beet.contrib.minify_json import beet_default as minify_json

from util import get_minecraft_version
from .test import include_tests, strip_tests


DEFAULT_OUT_DIR = Path("dist")

logger = getLogger(__name__)


class OutputOptions(PluginOptions):
    dev: bool = False


class PackageBuilder:
    """Service that handles how the pack is saved and published."""
    
    opts: OutputOptions
    mcversion: str
    out_dir: Path
    out_filepath: Path

    def __init__(self, ctx: Context):
        logger.info(f"\033[1;37mProject: '{ctx.directory}'\033[0m")
        self.opts = ctx.validate("output", OutputOptions)
        ctx.require(self.build)

    def build(self, ctx: Context):
        ctx.require(self.finalize)
        
        if self.opts.dev:
            ctx.require(self.test)
        else:
            ctx.require(self.release)
            ctx.require(strip_tests)

        yield # wait for pipeline...

        if ctx.meta.get("minify"):
            ctx.require(minify_json)
            logger.info("Files have been minified")
        
        self.mcversion = get_minecraft_version(ctx, True)
        self.out_dir = ctx.output_directory if ctx.output_directory else DEFAULT_OUT_DIR

    def finalize(self, _: Context):
        yield
        logger.info(f"\033[1;36mSaved to: '{self.out_filepath}'\033[0m")

    def test(self, ctx : Context):
        """
        Saves a development version of the pack to the output directory with tests included.  
        See: :func:`beet_default`
        """
        ctx.require(include_tests)
        yield # wait until all dependant pipelines finish (the exit phase)

        filename = f"{ctx.project_id}_v{ctx.project_version}-dev{f'_[{self.mcversion}]' if self.mcversion else ''}"
        
        self.out_filepath = ctx.data.save(
            path=self.out_dir/filename,
            zipped=ctx.data.zipped,
            overwrite=True,
        )

    def release(self, ctx : Context):
        """
        Saves a release build of the pack.
        See: :func:`beet_default`
        """
        yield # wait until all dependant pipelines finish (the exit phase)

        filename = f"{ctx.project_id}_v{ctx.project_version}{f'_[{self.mcversion}]' if self.mcversion else ''}"
        
        self.out_filepath = ctx.data.save(
            path=self.out_dir/filename,
            zipped=ctx.data.zipped,
            overwrite=True,
        )


def beet_default(ctx : Context):
    """
    Saves pack to the output directory using the appropriate naming conventions
    during the exit phase.
    This plugin should wrap all other plugins (via require) at the beginning of the pipeline.
    """
    ctx.inject(PackageBuilder)