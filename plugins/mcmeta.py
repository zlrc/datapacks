from beet import Context
from util import get_commit_hash

def beet_default(ctx : Context):
    """Formats pack.mcmeta with the appropriate metadata"""
    yield # wait until all dependant pipelines finish (the exit phase)
    
    for pack in ctx.packs:
        pack.description = [
            ctx.project_name,
            "\n",
            {
                "text": ctx.project_description,
                "color": "#AAAAAA"
            }
        ]
        pack.mcmeta.data.update({
            "version": ctx.project_version,
            "commit": get_commit_hash()
        })