from beet import Context
from pathlib import Path
from util import get_minecraft_version


def beet_default(ctx : Context):
    """
    Saves pack to the output directory using the appropriate naming conventions
    during the exit phase.
    This plugin should wrap all other plugins (via require) at the beginning of the pipeline.
    """
    mcversion : str = get_minecraft_version(ctx)
    out_dir : Path = ctx.output_directory
    yield # wait until all dependant pipelines finish (the exit phase)
    
    ctx.data.save(
        path=out_dir/f"{ctx.project_id}_v{ctx.project_version}{f'_[{mcversion}]' if mcversion else ''}",
        zipped=ctx.data.zipped,
        overwrite=True,
    )