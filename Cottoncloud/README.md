# CottonCloud

CottonCloud is a desktop file-drive prototype built with PyQt6. It keeps imported files in a local vault on this computer; it does not connect to an online storage service.

## Features

- Import files into the local CottonCloud vault
- Create and browse nested folders
- Search, sort, and switch between grid and list views
- Mark files as favorites or shared
- Move items to Trash, restore them, or permanently delete them
- Automatic cleanup of Trash items after 30 days
- Light and dark themes, saved with your local preferences

## Run

From this folder:

```powershell
python -m pip install -r requirements.txt
python main.py
```

## Run tests

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
```

The database and imported files are created under `storage/`.
