"""An extension of beet's installation advancement plugin.

Differences from the original:
* Allows `author_skull_owner` to contain a texture data json 
  encoded in base64, rather than a username.
* Project advancements default to `project_id:installed` instead of `author_namespace:project_id/installed`.
* A meta alias: 'advancement'. Overrides settings configured under 'installation_advancement'; for use with
  broadcasted and extended beet configs that would like to override parts of their parent config.

Reference: https://minecraft.wiki/w/Mojang_API#Query_player%27s_skin_and_cape
"""

import beet.contrib.installation_advancement as ia

from beet import Advancement, Context
from beet.core.utils import TextComponent

from util import get_supported_formats_range, is_base64


def beet_default(ctx: Context):
    ctx.require(installation_advancement)


def installation_advancement(ctx: Context):
    old_create_author_advancement = ia.create_author_advancement
    
    # Grab the config
    if "advancement" in ctx.meta:
        ctx.meta["installation_advancement"] |= ctx.meta["advancement"] # updates config with overridden values
    opts = ctx.validate("installation_advancement", ia.InstallationAdvancementOptions)

    # Resolve the project advancement path
    project_namespace = opts.project_namespace or ctx.project_id
    project_advancement_path = (
        opts.project_advancement_path
        or f"{project_namespace}:installed"
    )
    ctx.meta["installation_advancement"]["project_advancement_path"] = project_advancement_path

    # Resolve the skull_owner option
    if opts.author_skull_owner and is_base64(opts.author_skull_owner):
        ia.create_author_advancement = create_author_advancement_base64
    
    # Generate advancements
    ctx.require(ia.installation_advancement)
    ctx.require(patch_root_advancement)

    ia.create_author_advancement = old_create_author_advancement # restores the original function


def patch_root_advancement(ctx: Context):
    """Patch the `global:root` advancement for datapack formats 71 and higher"""
    yield
    formats = get_supported_formats_range(ctx.data.supported_formats or ctx.data.pack_format)

    if formats[0] < (71,0):
        return # skip if min_format is less than 71
    
    root = ctx.data.advancements.get("global:root")

    if not root:
        return
    
    root.data["display"]["background"] = "minecraft:block/gray_concrete"


def create_author_advancement_base64(
    author: TextComponent,
    author_description: TextComponent,
    skull_owner: str,
):
    return Advancement(
        {
            "display": {
                "title": author,
                "description": author_description,
                "icon": {
                    "id": "minecraft:player_head",
                    "components": {
                        "minecraft:profile": {
                            "properties": [
                                {
                                    "name": "textures",
                                    "value": skull_owner
                                }
                            ]
                        }
                    }
                },
                "show_toast": False,
                "announce_to_chat": False,
            },
            "parent": "global:root",
            "criteria": {"trigger": {"trigger": "minecraft:tick"}},
        }
    )