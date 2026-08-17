#!/usr/bin/env python3
"""Tests for stop.py. Run: python3 test_stop.py"""
import unittest

import stop


class CmdMatchTests(unittest.TestCase):
    def test_nop_web_dll(self):
        self.assertTrue(stop.is_nop_web_cmd("/usr/local/share/dotnet/dotnet exec /tmp/Nop.Web.dll"))

    def test_dotnet_run_nop_web_project(self):
        self.assertTrue(stop.is_nop_web_cmd("dotnet run --project Presentation/Nop.Web/Nop.Web.csproj"))

    def test_bare_nop_web(self):
        self.assertTrue(stop.is_nop_web_cmd("/Users/me/code/demo/nopCommerce/src/Presentation/Nop.Web/bin/Debug/net10.0/Nop.Web"))

    def test_ignores_postgres(self):
        self.assertFalse(stop.is_nop_web_cmd("/opt/homebrew/opt/postgresql@16/bin/postgres -D /opt/homebrew/var/postgresql@16"))

    def test_ignores_psql(self):
        self.assertFalse(stop.is_nop_web_cmd("psql -d nopcommerce"))

    def test_ignores_unrelated_dotnet(self):
        self.assertFalse(stop.is_nop_web_cmd("dotnet run --project OtherApp/OtherApp.csproj"))

    def test_ignores_cursor(self):
        self.assertFalse(stop.is_nop_web_cmd("/Applications/Cursor.app/Contents/MacOS/Cursor"))

    def test_dotnet_run_from_nop_web_cwd(self):
        self.assertTrue(
            stop.is_nop_web_process_cmd(
                "dotnet run",
                cwd="/Users/me/code/demo/nopCommerce/src/Presentation/Nop.Web",
            )
        )

    def test_dotnet_run_from_other_cwd_is_ignored(self):
        self.assertFalse(
            stop.is_nop_web_process_cmd(
                "dotnet run",
                cwd="/Users/me/code/other-app",
            )
        )


class DockerNameTests(unittest.TestCase):
    def test_compose_web_container(self):
        self.assertTrue(stop.is_nop_compose_container("nopcommerce"))

    def test_compose_db_container_is_compose(self):
        self.assertTrue(stop.is_nop_compose_container("nopcommerce_postgres_server"))

    def test_ignores_unrelated_container(self):
        self.assertFalse(stop.is_nop_compose_container("redis"))
        self.assertFalse(stop.is_nop_compose_container("nopcommerce-unrelated-tool"))


class PlanTests(unittest.TestCase):
    def test_nothing_running_is_idle(self):
        plan = stop.plan(dotnet_pids=[], compose_up=False)
        self.assertEqual(plan["action"], "idle")

    def test_dotnet_only(self):
        plan = stop.plan(dotnet_pids=[42], compose_up=False)
        self.assertEqual(plan["action"], "stop-dotnet")
        self.assertEqual(plan["pids"], [42])

    def test_compose_only(self):
        plan = stop.plan(dotnet_pids=[], compose_up=True)
        self.assertEqual(plan["action"], "stop-compose")

    def test_both(self):
        plan = stop.plan(dotnet_pids=[42, 43], compose_up=True)
        self.assertEqual(plan["action"], "stop-both")
        self.assertEqual(plan["pids"], [42, 43])


if __name__ == "__main__":
    unittest.main()
