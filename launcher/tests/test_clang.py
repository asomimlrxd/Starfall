"""Clang (zig cc) as the optional game-code compiler: the driver, the setup switch and a module's compiler kept on recompilation."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import switchrecomp  # noqa: E402
from launcher import code_update, core  # noqa: E402


class ClangTest(unittest.TestCase):
    def test_zig_runs_as_cc_for_the_host(self):
        self.assertEqual(switchrecomp.cc_cmd(["C:/t/zig.exe", "-O2", "-c", "a.c"])[:4], ["C:/t/zig.exe", "cc", "-target", switchrecomp.ZIG_TARGET])
        self.assertEqual(switchrecomp.cc_cmd(["gcc", "-O2"]), ["gcc", "-O2"])
        env = switchrecomp.cc_env("C:/t/zig.exe")
        self.assertIn("ZIG_GLOBAL_CACHE_DIR", env)
        self.assertNotIn("ZIG_GLOBAL_CACHE_DIR", switchrecomp.cc_env("C:/t/x86_64-w64-mingw32-gcc.exe"))

    def test_the_processor_level_is_spelled_as_zig_wants_it(self):
        command = switchrecomp.cc_cmd(["zig", "-O2", "-march=x86-64-v3", "-march=native", "-c", "a.c"])
        self.assertIn("-march=x86_64_v3", command)
        self.assertIn("-march=native", command)
        self.assertNotIn("-march=x86-64-v3", command)
        self.assertEqual(switchrecomp.cc_cmd(["gcc", "-march=x86-64-v3"]), ["gcc", "-march=x86-64-v3"])

    def test_the_processor_query_makes_no_object(self):
        """zig cc -### -c exits 1: it looks for the object that -### never makes, and every --native build with Clang stopped there."""
        with mock.patch.object(switchrecomp, "compiler_output", return_value=b'"-cc1" "-E" "-target-cpu" "znver4"') as query:
            self.assertEqual(len(switchrecomp.native_target("zig", ["-march=native"], {})), 1)
        self.assertIn("-###", query.call_args.args)
        self.assertNotIn("-c", query.call_args.args)

    def test_the_processor_is_part_of_the_object_key(self):
        def key(target, flags=("-march=native",)):
            switchrecomp._contexts.clear()
            with mock.patch.object(switchrecomp, "_object_cache_context", return_value="context"), \
                    mock.patch.object(switchrecomp, "native_target", return_value=[target]):
                return switchrecomp.object_cache_context("zig", list(flags), {})
        self.addCleanup(switchrecomp._contexts.clear)
        self.assertNotEqual(key("znver4"), key("raptorlake"))
        self.assertEqual(key("znver4", ()), key("raptorlake", ()))
        with mock.patch.dict(os.environ, SWR_CFLAGS="-march=native"):   # an update of a --native module gives the flag again
            self.assertEqual(switchrecomp.extra_cflags("zig", True), ["-march=native"])
        self.assertTrue(switchrecomp.cacheable_flags(["-march=native"]))
        self.assertFalse(switchrecomp.cacheable_flags(["-march=native", "@flags"]))

    def test_a_clang_module_is_recognized(self):
        clang = {"inputs": {"compiler": {"driver": "zig-cc", "version": "clang version 20"}}}
        gcc = {"inputs": {"compiler": {"version": "gcc 16"}}}
        self.assertTrue(code_update.module_clang(clang))   # Windows and Linux: the driver is what counts
        self.assertFalse(code_update.module_clang(gcc))
        self.assertFalse(code_update.module_clang(None))

    @unittest.skipUnless(core.WINDOWS, "the Windows setup script")
    def test_setup_gets_the_switch_only_when_asked(self):
        seen = []

        def fake(command, **kw):
            seen.append("-Clang" in command)
            raise OSError("stop")
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(core.subprocess, "Popen", side_effect=fake), \
                mock.patch.object(core, "source_lacks", return_value=()), mock.patch.object(core, "check_game_version"), \
                mock.patch.object(core, "install_jobs", return_value=4), mock.patch.object(core, "windows_memory_preflight", return_value="low"):
            for clang in (False, True, None):
                with self.assertRaises(OSError):
                    core.install_from_files(tmp, Path(tmp) / "games", clang=clang)
        self.assertEqual(seen, [False, True, True])   # None: Clang, the default on Windows

    def test_linux_setup_provisions_shader_tools_and_uses_zig_when_needed(self):
        command = ["bash", "build-orbitals-linux.sh", "data", "games", "4"]
        ready = {"cxx": "/local/zig/zig"}
        with (tempfile.TemporaryDirectory() as tmp, mock.patch.object(core, "WINDOWS", False),
              mock.patch.object(core.sys, "platform", "linux"),
              mock.patch.object(core, "linux_install_command", return_value=command),
              mock.patch.object(core, "linux_dependencies", return_value=ready) as deps,
              mock.patch.object(core.os, "access", return_value=False),
              mock.patch.object(core, "source_lacks", return_value=()), mock.patch.object(core, "check_game_version"),
              mock.patch.object(core.subprocess, "Popen", side_effect=OSError("stop")) as spawn):
            local = Path(tmp) / "player data"
            for clang, gcc in ((False, None), (False, "/usr/bin/gcc"), (True, "/usr/bin/gcc")):
                with (self.subTest(clang=clang, gcc=gcc), self.assertRaises(OSError),
                      mock.patch.object(core.shutil, "which", return_value=gcc)):
                    core.install_from_files(tmp, Path(tmp) / "games", clang=clang, local=local)
                using_zig = clang or not gcc
                self.assertEqual(deps.call_args.args[:2], (local, ["dotnet", "spirv"] + (["zig"] if using_zig else [])))
                self.assertEqual(spawn.call_args.kwargs["env"].get("ORBITALS_CLANG"), "1" if using_zig else None)
                self.assertEqual(spawn.call_args.kwargs["env"].get("ORBITALS_ZIG"), ready["cxx"] if using_zig else None)


if __name__ == "__main__":
    unittest.main()
