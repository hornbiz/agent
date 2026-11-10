from __future__ import annotations

import unittest

from agent.bench import _patch_changed_files, should_rebuild_assets_for_patch

GIT_DIFF_PATCH = """diff --git a/hornbiz/resources/pos.py b/hornbiz/resources/pos.py
index 3013491..d8692fd 100644
--- a/hornbiz/resources/pos.py
+++ b/hornbiz/resources/pos.py
@@ -10,7 +10,7 @@
 from hornbiz.resources import register
-from hornbiz.services import documents, taxes, till_rules
+from hornbiz.services import documents, privileges, taxes, till_rules
diff --git a/frontend/src/features/retail/Sheets.tsx b/frontend/src/features/retail/Sheets.tsx
index 53e9d6a..1f4f0b2 100644
--- a/frontend/src/features/retail/Sheets.tsx
+++ b/frontend/src/features/retail/Sheets.tsx
@@ -1,4 +1,5 @@
 import x from "y"
+import z from "w"
diff --git a/hornbiz/www/removed.html b/hornbiz/www/removed.html
deleted file mode 100644
index e69de29..0000000
--- a/hornbiz/www/removed.html
+++ /dev/null
@@ -1 +0,1 @@
-gone
"""

PLAIN_UNIFIED_DIFF = """--- a/hornbiz/utils/audit.py
+++ b/hornbiz/utils/audit.py
@@ -1,3 +1,3 @@
-old
+new
--- a/hornbiz/www/speech.html
+++ b/hornbiz/www/speech.html
@@ -1,3 +1,3 @@
-old
+new
"""

QUOTED_PATHS_DIFF = """diff --git "a/frontend/src/my file.tsx" "b/frontend/src/my file.tsx"
index 53e9d6a..1f4f0b2 100644
--- "a/frontend/src/my file.tsx"
+++ "b/frontend/src/my file.tsx"
@@ -1,4 +1,5 @@
 import x from "y"
"""


class TestPatchChangedFiles(unittest.TestCase):
    def test_git_diff_headers_are_parsed(self):
        self.assertEqual(
            _patch_changed_files(GIT_DIFF_PATCH),
            [
                "hornbiz/resources/pos.py",
                "frontend/src/features/retail/Sheets.tsx",
                "hornbiz/www/removed.html",
            ],
        )

    def test_quoted_paths_are_parsed(self):
        self.assertEqual(
            _patch_changed_files(QUOTED_PATHS_DIFF),
            ["frontend/src/my file.tsx"],
        )

    def test_plain_unified_diff_uses_plus_lines(self):
        self.assertEqual(
            _patch_changed_files(PLAIN_UNIFIED_DIFF),
            ["hornbiz/utils/audit.py", "hornbiz/www/speech.html"],
        )

    def test_empty_patch_has_no_files(self):
        self.assertEqual(_patch_changed_files(""), [])


class TestShouldRebuildAssetsForPatch(unittest.TestCase):
    def test_frontend_file_triggers_rebuild(self):
        self.assertTrue(should_rebuild_assets_for_patch(GIT_DIFF_PATCH))
        self.assertTrue(should_rebuild_assets_for_patch(QUOTED_PATHS_DIFF))
        self.assertTrue(should_rebuild_assets_for_patch(PLAIN_UNIFIED_DIFF))

    def test_python_only_patch_does_not_rebuild(self):
        patch = (
            "diff --git a/hornbiz/utils/audit.py b/hornbiz/utils/audit.py\n"
            "--- a/hornbiz/utils/audit.py\n"
            "+++ b/hornbiz/utils/audit.py\n"
            "@@ -1,3 +1,3 @@\n"
            "-old\n"
            "+new\n"
        )
        self.assertFalse(should_rebuild_assets_for_patch(patch))

    def test_www_directory_triggers_rebuild_without_web_extensions(self):
        patch = (
            "diff --git a/hornbiz/www/data.json b/hornbiz/www/data.json\n"
            "--- a/hornbiz/www/data.json\n"
            "+++ b/hornbiz/www/data.json\n"
            "@@ -1 +1 @@\n"
            "-a\n"
            "+b\n"
        )
        self.assertTrue(should_rebuild_assets_for_patch(patch))

    def test_empty_patch_does_not_rebuild(self):
        self.assertFalse(should_rebuild_assets_for_patch(""))
