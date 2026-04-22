from pathlib import Path
from shutil import copy2
from typing import Optional, List
from openpyxl import Workbook
from db import DB_PATH
from models import get_items, get_tags

def backup_database(backup_dir: Path) -> Path:
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_path = backup_dir / f"inventory_backup_{DB_PATH.stat().st_mtime_ns}.db"
    copy2(DB_PATH, backup_path)
    return backup_path

def export_to_excel(output_path: Path,
                    only_status: Optional[str] = None):
    items = get_items(order_by="name")
    tags = {t.id: t.name for t in get_tags()}

    if only_status:
        items = [i for i in items if i.status == only_status]

    wb = Workbook()
    ws = wb.active
    ws.title = "Inventory"

    headers = ["ID", "Name", "Date Acquired (MM/YYYY)", "Tag", "Status"]
    ws.append(headers)

    for item in items:
        tag_name = tags.get(item.tag_id, "") if item.tag_id else ""
        date_str = f"{item.date_acquired_month:02d}/{item.date_acquired_year}"
        ws.append([
            item.id,
            item.name,
            date_str,
            tag_name,
            "In Storage" if item.status == "IN_STORAGE" else "Removed",
        ])

    wb.save(output_path)
