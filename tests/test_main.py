import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from main import main


class FakePage:
    def __init__(self) -> None:
        self.controls = []
        self.title = ""
        self.theme_mode = None

    def add(self, *controls) -> None:
        self.controls.extend(controls)

    def update(self) -> None:
        pass


class MainTests(unittest.TestCase):
    def test_initial_ui(self) -> None:
        page = FakePage()

        main(page)

        self.assertEqual(page.title, "Notes Markdown")
        self.assertEqual(len(page.controls), 2)


if __name__ == "__main__":
    unittest.main()
