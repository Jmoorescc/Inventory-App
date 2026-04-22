from pathlib import Path
from db import DB_PATH
from shutil import copy2

def set_sync_folder(folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "SYNC_TARGET.txt").write_text("Inventory sync folder", encoding="utf-8")

def sync_to_folder(folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "inventory.db"
    copy2(DB_PATH, target)

def sync_from_folder(folder: Path):
    source = folder / "inventory.db"
    if source.exists():
        copy2(source, DB_PATH)
