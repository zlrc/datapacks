"""Test that the example packs output as expected"""
from pytest_insta import SnapshotFixture
from beet import run_beet, DataPack

from pathlib import Path
from beet.pytest_plugin import FmtDataPack
from beet.library.test_utils import ignore_name
from plugins.test import TestFile


class FmtDataPackExt(FmtDataPack):
    """Beet's data pack snapshot format, but patched to load an extended namespace"""
    extension = ".data_pack_ext"
    
    def load(self, path: Path) -> DataPack:
        data_pack : DataPack = super().load(path)
        data_pack.load(path, extend_namespace=[TestFile])
        return ignore_name(data_pack)


def test_metadata(snapshot: SnapshotFixture):
    with run_beet(directory="examples/metadata") as ctx:
        assert snapshot("data_pack") == ctx.data


def test_overrides(snapshot: SnapshotFixture):
    with run_beet(directory="examples/override_vanilla") as ctx:
        assert snapshot("data_pack") == ctx.data


def test_packtest(snapshot: SnapshotFixture):
    pack_dir : str = "examples/packtest"
    with run_beet(directory=pack_dir, config=f"{pack_dir}/beet-release.json") as ctx:
        assert snapshot("stripped.data_pack") == ctx.data
    with run_beet(directory=pack_dir, config=f"{pack_dir}/beet-test.json") as ctx:
        assert snapshot("with_tests.data_pack_ext") == ctx.data