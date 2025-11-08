import json
import logging
import os
import shutil
from tempfile import NamedTemporaryFile
from typing import Any

import beet.toolchain.commands as commands
import click

from beet import Project, run_beet
from beet.toolchain.cli import beet

pass_project = click.make_pass_decorator(Project)


@beet.command()
@click.argument("id", metavar="PACK_ID")
def create(id: str):
    """Initializes a new pack using a boilerplate template."""
    
    BOILERPLATE_ID = "boilerplate"
    BOILERPLATE_PATH = os.path.join("examples", BOILERPLATE_ID)
    DEST_FOLDER = os.path.join("packs", id)

    if os.path.isdir(DEST_FOLDER):
        click.echo(f"A pack named '{id}' already exists at '{DEST_FOLDER}'!")
        return

    # Copy and rename folders
    pack_dir = shutil.copytree(BOILERPLATE_PATH, DEST_FOLDER)
    os.rename(os.path.join(pack_dir, "data", BOILERPLATE_ID), os.path.join(pack_dir, "data", id))

    # Read each file and replace instances of BOILERPLATE_ID with the new pack id
    for dirpath, _, files in os.walk(pack_dir):
        for filename in files:
            filepath = os.path.join(dirpath, filename)
            with open(filepath, 'r') as file: # read the file data
                data = file.read()
            
            data = data.replace(BOILERPLATE_ID, id)
            
            with open(filepath, 'w') as file: # write back into the file (overwriting existing text)
                file.write(data)
    
    click.echo(f"New pack initialized at '{pack_dir}'")


@beet.command()
@pass_project
@click.pass_context
@click.argument("packs", nargs=-1)
@click.option("-l", "--link", metavar="WORLD", help="Link the pack(s) to a world folder (unsupported).")
@click.option("--log", metavar="LEVEL", default="INFO", type=str, help="Set the logger level.")
def dev(ctx: click.Context, project: Project, packs: tuple[str, ...], link: str|None, log: int|str):
    """Build a development version of a pack."""
    
    PACKS_DIR = "packs"
    selected_packs: list[str] = []

    # Scan for pack directories

    if len(packs) == 0:
        packs = tuple(sorted(os.listdir(PACKS_DIR))) # select the entire packs directory
    
    selected_packs = [p for p in packs if os.path.isdir(os.path.join(PACKS_DIR, p))] # select directories only
    
    if len(selected_packs) == 0:
        click.echo("Could not find any packs to build!")
        return

    # Prepare to build

    num_packs = len(selected_packs)
    click.echo(f"\033[1;31mBuilding {num_packs} pack{'' if num_packs == 1 else 's'}: {', '.join(selected_packs)}")

    logger = logging.getLogger()
    logger.setLevel(log)

    with open("beet-test.json",'r') as config_file:
        config = json.load(config_file)
    config["broadcast"] = [os.path.join(PACKS_DIR, p) for p in selected_packs]
    
    build(config, ctx, project)
    click.echo("\n\033[1;32mDone!\033[0m")


def build(config: dict[str,Any], _ctx: click.Context, project: Project):
    """Builds a beet project using the provided config"""
    project.reset() # clears the previously cached config
    with run_beet(config, project.directory, True) as _:
        pass


def build_dynamic(config: dict[str,Any], ctx: click.Context, project: Project, link: str|None):
    """Runs the beet build process using a dynamic config written to a temporary file on disk"""
    
    config["directory"] = str(project.directory) # set working directory to where the command was invoked
    
    with NamedTemporaryFile(mode="wt", delete=False, suffix=".json") as f:
        project.config_path = f.name
        json.dump(config, f, indent=1)
    
    project.reset() # clears the previously cached config
    try:
        ctx.invoke(commands.build, link=link)
    finally:
        os.remove(f.name) # delete the temp file