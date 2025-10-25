from beet import Context
from logging import getLogger
from plugins.override import (
    OverrideFile, 
    load_override_files, 
    beet_default as override
)

logger = getLogger(__name__)

def beet_default(ctx: Context):
    """
    Copies every override file from the base pack onto each overlay.
    """
    ctx.require(load_override_files)
    ctx.require(override)
    yield
    
    if not ctx.data.overlays:
        logger.warning("Found no overlays to propagate overrides to!")
        return
    if not (overrides := ctx.data[OverrideFile]):
        logger.warning("Could not find any override files to propagate.")
        return

    for ov_data in ctx.data.overlays.values():
        logger.debug(f"Copying overrides to overlay: {ov_data.overlay_name}")
        ov_data[OverrideFile].merge(overrides)