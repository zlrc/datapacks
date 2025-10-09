from beet import Context
from pathlib import Path
from util import get_minecraft_version

DEFAULT_OUT_DIR = Path("dist")

def beet_default(ctx : Context):
    """
    Saves pack to the output directory using the appropriate naming conventions
    during the exit phase.
    This plugin should wrap all other plugins (via require) at the beginning of the pipeline.
    """
    yield # wait until all dependant pipelines finish (the exit phase)

    mcversion : str = get_minecraft_version(ctx, True)
    out_dir : Path = ctx.output_directory if ctx.output_directory else DEFAULT_OUT_DIR
    
    ctx.data.save(
        path=out_dir/f"{ctx.project_id}_v{ctx.project_version}{f'_[{mcversion}]' if mcversion else ''}",
        zipped=ctx.data.zipped,
        overwrite=True,
    )


def test(ctx : Context):
    """
    Saves a development version of the pack to the output directory with tests included.  
    See: :func:`beet_default`
    """
    yield # wait until all dependant pipelines finish (the exit phase)

    mcversion : str = get_minecraft_version(ctx, True)
    out_dir : Path = ctx.output_directory if ctx.output_directory else DEFAULT_OUT_DIR
    
    ctx.data.save(
        path=out_dir/f"{ctx.project_id}_v{ctx.project_version}-dev{f'_[{mcversion}]' if mcversion else ''}",
        zipped=ctx.data.zipped,
        overwrite=True,
    )