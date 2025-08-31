"""Helper Functions"""
from beet import Context

def get_minecraft_version(ctx : Context) -> str:
    """Returns a pack's supported Minecraft version(s) as a string"""
    return ctx.meta["mcversion"] if "mcversion" in ctx.meta else ctx.minecraft_version