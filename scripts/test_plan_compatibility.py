import io
import unittest
from unittest.mock import patch

import plan_compatibility as plan


class HostDiscoveryTests(unittest.TestCase):
    def discover(self, version, commit="b", monitor=True):
        release = {"tag_name": "v3.0.0", "draft": False, "prerelease": False}
        project = io.BytesIO(f'[project]\nversion = "{version}"'.encode())
        with patch.object(plan, "fetch_json", side_effect=[release, {"sha": "a"}, {"sha": commit}]), \
                patch.object(plan, "urlopen", return_value=project):
            return plan.discover_hosts(monitor=monitor)

    def test_monitor_pins_stable_and_development_commits(self):
        self.assertEqual(self.discover("3.1.0-dev"), [
            {"host_version": "3.0.0", "host_ref": "a"},
            {"host_version": "3.1.0-dev", "host_ref": "b"},
        ])

    def test_monitor_distinguishes_two_commits_with_the_same_version(self):
        self.assertEqual(self.discover("3.0.0")[1]["suffix"], " (main)")
        self.assertEqual(len(self.discover("3.0.0", commit="a")), 1)
        self.assertEqual(len(self.discover("3.0.0", monitor=False)), 1)

    def test_invalid_main_version(self):
        with self.assertRaises(ValueError):
            self.discover("unknown")
