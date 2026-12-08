from __future__ import annotations

import unittest

from agent.bench import _rebuild_command, _rebuild_docker_command


class TestRebuildCommand(unittest.TestCase):
    def test_full_build_relinks_assets_in_cached_pass(self):
        self.assertEqual(
            _rebuild_command(None),
            "bench build && bench build --using-cached",
        )

    def test_single_app_build_relinks_assets_in_cached_pass(self):
        self.assertEqual(
            _rebuild_command(["hornbiz"]),
            "bench build --app hornbiz && bench build --app hornbiz --using-cached",
        )

    def test_multiple_apps_build_relinks_assets_in_cached_pass(self):
        self.assertEqual(
            _rebuild_command(["hornbiz", "erpnext"]),
            "bench build --apps hornbiz,erpnext && bench build --apps hornbiz,erpnext --using-cached",
        )

    def test_in_place_single_app_uses_apps_flag(self):
        self.assertEqual(
            _rebuild_command(["hornbiz"], is_inplace=True),
            "bench build --apps hornbiz && bench build --apps hornbiz --using-cached",
        )

    def test_docker_command_runs_chain_inside_container(self):
        self.assertEqual(
            _rebuild_docker_command(["hornbiz"]),
            "bash -lc 'bench build --app hornbiz && bench build --app hornbiz --using-cached'",
        )
