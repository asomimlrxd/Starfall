import tempfile
import unittest
from pathlib import Path

from launcher import core, reports


class GameLogSummaryTests(unittest.TestCase):
    def test_the_launcher_log_gets_the_lines_reports_need(self):
        # Players who install through RecompLauncher send the launcher log: it carries the game's controller, GPU and error lines
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            (run / "Orbitals.log").write_text(
                "[   0.87] gamepads: SDL3 backend\n"
                "[   1.02] gamepads: SDL lists 0\n"
                "[   1.04] ipc: ISelfController cmd 91 (in 0 0 0 0) -> 0\n"
                "[   2.00] hid: ShowControllerSupport requested 2..2, pads 1/0, result 0 player(s), selected Npad 0\n"
                "[   4.00] hid: ShowControllerSupport requested 2..2, pads 1/0, result 0 player(s), selected Npad 0\n"
                "[   5.00] [vk] device: NVIDIA GeForce RTX 5070 Ti, NVIDIA driver 621.47\n"
                "[   6.00] fs: open failed C:\\Users\\Someone\\Games\\Orbitals\\x.pak: error 2\n",
                encoding="utf-8")
            with self.assertLogs(core.LOG, "INFO") as logs:
                core.finish_session(run, 0)
        lines = [line for line in logs.output if "event=game_log" in line]
        self.assertEqual(len(lines), 5)
        self.assertIn("gamepads: SDL lists 0", lines[1])
        self.assertIn("selected Npad 0 (x2)", lines[2])
        self.assertIn("RTX 5070 Ti", lines[3])
        self.assertNotIn("Someone", lines[4])
        self.assertFalse(any("ipc:" in line for line in lines))

    def test_a_session_without_a_game_log_adds_nothing(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertLogs(core.LOG, "INFO") as logs:
            core.finish_session(Path(tmp), 0)
        self.assertFalse(any("game_log" in line for line in logs.output))
        self.assertEqual(reports.GAME_LOG_READ, 8 * 1_048_576)


if __name__ == "__main__":
    unittest.main()
