from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from agent.bench import _mirror_new_assets_command, _rebuild_command, _rebuild_docker_command


class TestRebuildCommand(unittest.TestCase):
    def test_full_build_relinks_assets_in_cached_pass(self):
        self.assertEqual(
            _rebuild_command(None),
            f"{_mirror_new_assets_command(None)} "
            "bench build && bench build --using-cached",
        )

    def test_single_app_build_relinks_assets_in_cached_pass(self):
        self.assertEqual(
            _rebuild_command(["hornbiz"]),
            f"{_mirror_new_assets_command(['hornbiz'])} "
            "bench build --app hornbiz && bench build --app hornbiz --using-cached",
        )

    def test_multiple_apps_build_relinks_assets_in_cached_pass(self):
        self.assertEqual(
            _rebuild_command(["hornbiz", "erpnext"]),
            f"{_mirror_new_assets_command(['hornbiz', 'erpnext'])} "
            "bench build --apps hornbiz,erpnext && bench build --apps hornbiz,erpnext --using-cached",
        )

    def test_in_place_single_app_uses_apps_flag(self):
        self.assertEqual(
            _rebuild_command(["hornbiz"], is_inplace=True),
            f"{_mirror_new_assets_command(['hornbiz'])} "
            "bench build --apps hornbiz && bench build --apps hornbiz --using-cached",
        )

    def test_docker_command_runs_chain_inside_container(self):
        command = _rebuild_docker_command(["hornbiz"])
        self.assertTrue(command.startswith("bash -lc '"))
        self.assertTrue(
            command.endswith("bench build --app hornbiz && bench build --app hornbiz --using-cached'")
        )

    def _run_with_build(self, build: str) -> tuple[subprocess.CompletedProcess, Path]:
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for path in ("apps/shop/shop/public", "sites/assets/shop"):
            (root / path).mkdir(parents=True)
            (root / path / "old.js").write_text("old")
        command = f"{_mirror_new_assets_command(['shop'])} {build}"
        env = {**os.environ, "TMPDIR": str(root)}
        result = subprocess.run(["bash", "-c", command], cwd=root, env=env, timeout=30)
        return result, root / "sites/assets/shop"

    def test_new_files_are_served_while_the_build_still_runs(self):
        build = (
            "sleep 0.1; rm apps/shop/shop/public/old.js; echo new > apps/shop/shop/public/new.js; "
            "sleep 3; cat sites/assets/shop/new.js sites/assets/shop/old.js"
        )
        result, assets = self._run_with_build(build)
        self.assertEqual(result.returncode, 0)
        self.assertEqual((assets / "new.js").read_text(), "new\n")

    def test_failed_build_still_fails(self):
        result, _ = self._run_with_build("false && true")
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
