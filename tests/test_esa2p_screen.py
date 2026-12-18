import unittest

from scripts.esa2p_screen import CASES, screen


def fixture():
    targets = ("striped", "unknown", "smooth", "unknown")
    return {arm: [
        dict(id="development-" + case, answer=dict(prefix_sha256=case, terminated=True),
             assessment=dict(expected=t, normalized=t, verified=True, terminated=True))
        for case, t in zip(CASES, targets)] for arm in ("original", "reduced")}


class ScreenTests(unittest.TestCase):
    def test_equal_perfect(self):
        self.assertEqual(screen("tiles", fixture())["eligible"], ["original", "reduced"])

    def test_each_failure_blocks(self):
        for i in range(4):
            data = fixture()
            for rows in data.values():
                rows[i]["assessment"]["normalized"] = "wrong"
            self.assertEqual(screen("tiles", data)["decision"], "STOP_BEFORE_HELD")

    def test_unterminated(self):
        data = fixture()
        data["original"][1]["answer"]["terminated"] = False
        self.assertEqual(screen("tiles", data)["eligible"], ["reduced"])

    def test_invalid_inputs(self):
        for mutate in (lambda d: d.pop("original"), lambda d: d["original"].pop(),
                       lambda d: d["original"][0]["answer"].update(prefix_sha256="other"),
                       lambda d: d["original"][2]["assessment"].update(expected="unknown")):
            data = fixture()
            mutate(data)
            with self.assertRaises(ValueError):
                screen("tiles", data)
