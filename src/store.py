from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

METADATA_FILENAME = ".markdown_notes_mvp.json"
MARKDOWN_SUFFIXES = {".md", ".markdown"}


@dataclass(frozen=True)
class Note:
    path: str
    name: str
    group: str
    favorite: bool


class NoteStore:
    def __init__(self, root: str | Path):
        self.root = Path(root).expanduser().resolve()
        if not self.root.is_dir():
            raise NotADirectoryError(self.root)
        self.metadata_path = self.root / METADATA_FILENAME

    def list_notes(self) -> list[Note]:
        favorites = self._load_favorites()
        notes = []
        for path in self.root.rglob("*"):
            if path.is_symlink() or not path.is_file():
                continue
            if path.suffix.lower() not in MARKDOWN_SUFFIXES:
                continue
            relative = path.relative_to(self.root)
            relative_path = relative.as_posix()
            notes.append(
                Note(
                    path=relative_path,
                    name=path.name,
                    group=relative.parent.as_posix(),
                    favorite=relative_path in favorites,
                )
            )
        return sorted(
            notes,
            key=lambda note: (
                note.group.casefold(),
                note.name.casefold(),
                note.path.casefold(),
            ),
        )

    def read_note(self, relative_path: str) -> str:
        return self._note_path(relative_path).read_text(encoding="utf-8")

    def write_note(self, relative_path: str, content: str) -> None:
        self._note_path(relative_path).write_text(content, encoding="utf-8")

    def toggle_favorite(self, relative_path: str) -> bool:
        note_path = self._note_path(relative_path)
        normalized_path = note_path.relative_to(self.root).as_posix()
        favorites = self._load_favorites()
        if normalized_path in favorites:
            favorites.remove(normalized_path)
            favorite = False
        else:
            favorites.add(normalized_path)
            favorite = True
        self._save_favorites(favorites)
        return favorite

    def _note_path(self, relative_path: str) -> Path:
        relative = Path(relative_path)
        if relative.is_absolute():
            raise ValueError("Le chemin de la note doit être relatif.")
        candidate = (self.root / relative).resolve()
        try:
            candidate.relative_to(self.root)
        except ValueError as exc:
            raise ValueError(
                "La note doit rester dans le dossier sélectionné."
            ) from exc
        if candidate.suffix.lower() not in MARKDOWN_SUFFIXES or not candidate.is_file():
            raise FileNotFoundError(relative_path)
        return candidate

    def _load_favorites(self) -> set[str]:
        if not self.metadata_path.exists():
            return set()
        data = json.loads(self.metadata_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(
            data.get("favorites", []), list
        ):
            raise ValueError("Le fichier de favoris est invalide.")
        return {
            item for item in data.get("favorites", []) if isinstance(item, str)
        }

    def _save_favorites(self, favorites: set[str]) -> None:
        data = {"favorites": sorted(favorites)}
        temporary_path = self.metadata_path.with_suffix(".tmp")
        temporary_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temporary_path.replace(self.metadata_path)
