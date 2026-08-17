#!/usr/bin/env python3
"""Tests for detect.py. Run: python3 test_detect.py"""
import json
import os
import tempfile
import unittest

import detect


class ClassifyTests(unittest.TestCase):
    def test_connection_and_tables_is_installed(self):
        self.assertEqual(detect.classify(True, True), "installed")

    def test_connection_without_probe_is_installed(self):
        self.assertEqual(detect.classify(True, None), "installed")

    def test_connection_without_tables_is_stale(self):
        self.assertEqual(detect.classify(True, False), "stale-config")

    def test_tables_without_connection_is_orphan(self):
        self.assertEqual(detect.classify(False, True), "orphan-database")

    def test_neither_needs_install(self):
        self.assertEqual(detect.classify(False, False), "needs-install")

    def test_no_connection_and_no_probe_needs_install(self):
        self.assertEqual(detect.classify(False, None), "needs-install")


class ConnectionStringTests(unittest.TestCase):
    def test_reads_appsettings_connection_string(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "appsettings.json"), "w") as f:
                json.dump({
                    "ConnectionStrings": {
                        "ConnectionString": "Host=localhost;Database=nopcommerce;Username=me",
                        "DataProvider": "postgresql",
                    }
                }, f)
            self.assertTrue(detect.has_connection_string(tmp))

    def test_empty_connection_string_is_not_installed(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "appsettings.json"), "w") as f:
                json.dump({
                    "ConnectionStrings": {
                        "ConnectionString": "",
                        "DataProvider": "postgresql",
                    }
                }, f)
            self.assertFalse(detect.has_connection_string(tmp))

    def test_missing_appsettings_is_not_installed(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertFalse(detect.has_connection_string(tmp))

    def test_does_not_treat_legacy_dataSettings_absence_as_uninstalled_when_appsettings_has_cs(self):
        """Modern nopCommerce stores the CS in appsettings.json, not dataSettings.json."""
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "appsettings.json"), "w") as f:
                json.dump({
                    "ConnectionStrings": {
                        "ConnectionString": "Host=localhost;Database=nopcommerce;Username=me",
                    }
                }, f)
            self.assertFalse(os.path.exists(os.path.join(tmp, "dataSettings.json")))
            self.assertTrue(detect.has_connection_string(tmp))

    def test_legacy_dataSettings_json_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "dataSettings.json"), "w") as f:
                json.dump({"DataConnectionString": "Host=localhost;Database=nopcommerce"}, f)
            self.assertTrue(detect.has_connection_string(tmp))

    def test_utf8_bom_appsettings_still_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            payload = json.dumps({
                "ConnectionStrings": {
                    "ConnectionString": "Host=localhost;Database=nopcommerce;Username=me",
                }
            })
            with open(os.path.join(tmp, "appsettings.json"), "w", encoding="utf-8") as f:
                f.write("\ufeff" + payload)
            self.assertTrue(detect.has_connection_string(tmp))


class ProbeParseTests(unittest.TestCase):
    def test_psql_t_true(self):
        self.assertTrue(detect.parse_probe_output("t\n"))

    def test_psql_f_false(self):
        self.assertFalse(detect.parse_probe_output("f\n"))

    def test_empty_output_is_false(self):
        self.assertFalse(detect.parse_probe_output("\n"))


if __name__ == "__main__":
    unittest.main()
