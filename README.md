# MVP Notes Markdown

Petite application mobile Android réalisée avec Flet et Python.

## Fonctionnalités

- Ouvrir un dossier avec le sélecteur de fichiers Android.
- Afficher les fichiers `.md` et `.markdown`.
- Grouper les notes selon leurs sous-dossiers.
- Lire et modifier le contenu Markdown en UTF-8.
- Enregistrer les modifications dans le fichier d’origine.
- Ajouter ou retirer des favoris et filtrer les notes favorites.

Les favoris sont enregistrés dans `.markdown_notes_mvp.json` à la racine du dossier choisi. Les groupes correspondent aux sous-dossiers.

## Lancer l’application

Depuis ce dossier :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

## Tester la gestion des fichiers

```bash
python -m unittest discover -s tests -v
```

## Construire l’APK Android

Les prérequis Flutter et Android SDK de Flet doivent être installés. Puis, depuis ce dossier :

```bash
flet build apk -v
```

L’APK est généré dans `build/apk/`. Pour installer et tester sur un appareil Android connecté :

```bash
flet run --android
```

Documentation de publication Android : https://flet.dev/docs/publish/android/
