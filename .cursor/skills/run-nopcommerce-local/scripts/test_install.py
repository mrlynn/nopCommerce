#!/usr/bin/env python3
"""Tests for install.py helpers. Run: python3 test_install.py"""
import unittest

import install

INSTALL_HTML = """
<html><body>
<form id="installation-form" method="post">
<input name="__RequestVerificationToken" type="hidden" value="TOKEN123" />
<input name="AdminEmail" />
</form>
</body></html>
"""

STOREFRONT_HTML = """
<html><body>
<div class="header">Welcome to our store</div>
</body></html>
"""


class PageDetectionTests(unittest.TestCase):
    def test_install_page(self):
        self.assertTrue(install.is_install_page(INSTALL_HTML))
        self.assertFalse(install.is_install_page(STOREFRONT_HTML))

    def test_extract_token(self):
        self.assertEqual(install.extract_token(INSTALL_HTML), "TOKEN123")

    def test_extract_token_missing(self):
        with self.assertRaises(ValueError):
            install.extract_token(STOREFRONT_HTML)


class FormTests(unittest.TestCase):
    def test_homebrew_form_uses_raw_connection_string(self):
        form = install.build_form(
            token="TOKEN123",
            username="michael.lynn",
            admin_email="admin@yourStore.com",
            admin_password="Admin123!",
        )
        self.assertEqual(form["__RequestVerificationToken"], "TOKEN123")
        self.assertEqual(form["DataProvider"], "3")
        self.assertEqual(form["ConnectionStringRaw"], "true")
        self.assertIn("Host=localhost", form["ConnectionString"])
        self.assertIn("Database=nopcommerce", form["ConnectionString"])
        self.assertIn("Username=michael.lynn", form["ConnectionString"])
        self.assertEqual(form["CreateDatabaseIfNotExists"], "true")
        self.assertEqual(form["InstallSampleData"], "true")
        self.assertEqual(form["SubscribeNewsletters"], "false")
        self.assertEqual(form["AdminPassword"], "Admin123!")
        self.assertEqual(form["ConfirmPassword"], "Admin123!")
        # Empty Homebrew password must not go through the wizard Password field
        self.assertNotIn("Password", form)


if __name__ == "__main__":
    unittest.main()
