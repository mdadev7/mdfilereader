import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from store import METADATA_FILENAME, NoteStore


class NoteStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def write_note(self, relative_path: str, content: str = "# Note") -> None:
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_lists_markdown_notes_with_groups(self) -> None:
        self.write_note("racine.md")
        self.write_note("travail/idees.md")
        self.write_note("travail/ignore.txt")

        notes = {note.path: note for note in NoteStore(self.root).list_notes()}

        self.assertEqual(set(notes), {"racine.md", "travail/idees.md"})
        self.assertEqual(notes["racine.md"].group, ".")
        self.assertEqual(notes["travail/idees.md"].group, "travail")

    def test_reads_and_writes_utf8_markdown(self) -> None:
        self.write_note("café.md", "# Bonjour")
        store = NoteStore(self.root)

        store.write_note("café.md", "# Café\n")

        self.assertEqual(store.read_note("café.md"), "# Café\n")

    def test_persists_and_removes_favorites(self) -> None:
        self.write_note("travail/idees.md")
        store = NoteStore(self.root)

        self.assertTrue(store.toggle_favorite("travail/idees.md"))
        notes = {note.path: note for note in store.list_notes()}
        self.assertTrue(notes["travail/idees.md"].favorite)
        metadata = json.loads(
            (self.root / METADATA_FILENAME).read_text(encoding="utf-8")
        )
        self.assertEqual(metadata["favorites"], ["travail/idees.md"])

        self.assertFalse(store.toggle_favorite("travail/idees.md"))
        self.assertEqual(
            json.loads(
                (self.root / METADATA_FILENAME).read_text(encoding="utf-8")
            )["favorites"],
            [],
        )

    def test_rejects_paths_outside_the_selected_folder(self) -> None:
        store = NoteStore(self.root)

        with self.assertRaises(ValueError):
            store.read_note("../secret.md")


if __name__ == "__main__":
    unittest.main()
