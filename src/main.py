from __future__ import annotations

from dataclasses import replace

import flet as ft

from store import Note, NoteStore


def main(page: ft.Page) -> None:
    page.title = "Notes Markdown"
    page.theme_mode = ft.ThemeMode.SYSTEM

    store: NoteStore | None = None
    current_note: Note | None = None
    show_favorites_only = False

    async def open_folder(e: ft.Event[ft.FilledButton]) -> None:
        nonlocal store, current_note
        try:
            selected_directory = await file_picker.get_directory_path(
                dialog_title="Ouvrir le dossier des notes"
            )
            if not selected_directory:
                return
            store = NoteStore(selected_directory)
            current_note = None
            folder_label.value = str(store.root)
            status_label.value = ""
            notes_panel.visible = True
            editor_panel.visible = False
            render_notes()
            page.update()
        except (OSError, ValueError) as exc:
            status_label.value = str(exc)
            page.update()

    def open_note(relative_path: str) -> None:
        nonlocal current_note
        if store is None:
            return
        try:
            note = next(
                note for note in store.list_notes() if note.path == relative_path
            )
            editor_title.value = note.path
            editor.value = store.read_note(relative_path)
            favorite_button.selected = note.favorite
            editor_status.value = ""
            current_note = note
            notes_panel.visible = False
            editor_panel.visible = True
            page.update()
        except (OSError, ValueError, StopIteration) as exc:
            status_label.value = str(exc) or "Note introuvable."
            page.update()

    def back_to_notes(e: ft.Event[ft.TextButton]) -> None:
        nonlocal current_note
        current_note = None
        notes_panel.visible = True
        editor_panel.visible = False
        render_notes()
        page.update()

    def save_note(e: ft.Event[ft.FilledButton]) -> None:
        if store is None or current_note is None:
            return
        try:
            store.write_note(current_note.path, editor.value)
            editor_status.value = "Note enregistrée."
        except OSError as exc:
            editor_status.value = str(exc)
        page.update()

    def toggle_favorite(e: ft.Event[ft.IconButton]) -> None:
        nonlocal current_note
        if store is None or current_note is None:
            return
        try:
            favorite = store.toggle_favorite(current_note.path)
            current_note = replace(current_note, favorite=favorite)
            favorite_button.selected = favorite
            editor_status.value = "Favori mis à jour."
            render_notes()
        except (OSError, ValueError) as exc:
            editor_status.value = str(exc)
        page.update()

    def filter_favorites(e: ft.Event[ft.Checkbox]) -> None:
        nonlocal show_favorites_only
        show_favorites_only = bool(favorites_filter.value)
        render_notes()
        page.update()

    def render_notes() -> None:
        notes_list.controls.clear()
        if store is None:
            notes_list.controls.append(
                ft.Text("Ouvrez un dossier pour afficher vos notes Markdown.")
            )
            return
        try:
            notes = store.list_notes()
        except (OSError, ValueError) as exc:
            notes_list.controls.append(ft.Text(str(exc)))
            return
        if show_favorites_only:
            notes = [note for note in notes if note.favorite]
        if not notes:
            message = (
                "Aucune note favorite."
                if show_favorites_only
                else "Aucune note Markdown dans ce dossier."
            )
            notes_list.controls.append(ft.Text(message))
            return
        current_group = None
        for note in notes:
            group = "Racine" if note.group == "." else note.group
            if group != current_group:
                notes_list.controls.append(
                    ft.Text(group, size=18, weight=ft.FontWeight.BOLD)
                )
                current_group = group
            notes_list.controls.append(
                ft.ListTile(
                    title=ft.Text(note.name),
                    subtitle=ft.Text(
                        note.path,
                        max_lines=1,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
                    leading=ft.Icon(
                        ft.Icons.STAR
                        if note.favorite
                        else ft.Icons.DESCRIPTION_OUTLINED
                    ),
                    on_click=lambda e, path=note.path: open_note(path),
                )
            )

    file_picker = ft.FilePicker()
    folder_label = ft.Text(
        "Aucun dossier ouvert",
        max_lines=2,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    status_label = ft.Text("", max_lines=2)
    favorites_filter = ft.Checkbox(
        label="Favoris uniquement",
        value=False,
        on_change=filter_favorites,
    )
    notes_list = ft.ListView(expand=True, spacing=4, divider_thickness=1)
    notes_panel = ft.Column(
        controls=[
            ft.Text("Notes Markdown", size=28, weight=ft.FontWeight.BOLD),
            ft.FilledButton(
                content="Ouvrir un dossier",
                icon=ft.Icons.FOLDER_OPEN_OUTLINED,
                on_click=open_folder,
            ),
            folder_label,
            favorites_filter,
            status_label,
            notes_list,
        ],
        expand=True,
        spacing=12,
    )
    editor_title = ft.Text(
        "",
        size=20,
        weight=ft.FontWeight.BOLD,
        max_lines=2,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    editor = ft.TextField(
        label="Contenu Markdown",
        multiline=True,
        min_lines=8,
        max_lines=16,
        expand=True,
    )
    editor_status = ft.Text("", max_lines=2)
    favorite_button = ft.IconButton(
        icon=ft.Icons.STAR_BORDER,
        selected_icon=ft.Icons.STAR,
        tooltip="Ajouter ou retirer des favoris",
        on_click=toggle_favorite,
    )
    editor_panel = ft.Column(
        controls=[
            editor_title,
            editor,
            editor_status,
            ft.Row(
                controls=[
                    ft.TextButton(
                        content="Retour",
                        icon=ft.Icons.ARROW_BACK,
                        on_click=back_to_notes,
                    ),
                    ft.FilledButton(
                        content="Enregistrer",
                        icon=ft.Icons.SAVE_OUTLINED,
                        on_click=save_note,
                    ),
                    favorite_button,
                ]
            ),
        ],
        expand=True,
        spacing=12,
        visible=False,
    )

    page.add(
        file_picker,
        ft.SafeArea(
            expand=True,
            content=ft.Container(
                padding=16,
                expand=True,
                content=ft.Column(
                    controls=[notes_panel, editor_panel],
                    expand=True,
                ),
            ),
        ),
    )
    render_notes()
    page.update()


if __name__ == "__main__":
    ft.run(main)
