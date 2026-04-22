from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
from db import get_connection

@dataclass
class Tag:
    id: int
    name: str

@dataclass
class Item:
    id: int
    name: str
    date_acquired_month: int
    date_acquired_year: int
    tag_id: Optional[int]
    status: str

def get_tags() -> List[Tag]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM tags ORDER BY name")
    rows = cur.fetchall()
    conn.close()
    return [Tag(id=r[0], name=r[1]) for r in rows]

def create_tag(name: str) -> Tag:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO tags (name) VALUES (?)", (name,))
    conn.commit()
    tag_id = cur.lastrowid
    conn.close()
    return Tag(id=tag_id, name=name)

def get_items(order_by: str = "name") -> List[Item]:
    allowed = {
        "name": "i.name",
        "tag": "t.name",
        "date": "i.date_acquired_year, i.date_acquired_month",
        "status": "i.status"
    }
    order_clause = allowed.get(order_by, "i.name")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"""
        SELECT i.id, i.name, i.date_acquired_month, i.date_acquired_year,
               i.tag_id, i.status
        FROM items i
        LEFT JOIN tags t ON i.tag_id = t.id
        ORDER BY {order_clause}
    """)
    rows = cur.fetchall()
    conn.close()
    return [
        Item(
            id=r[0],
            name=r[1],
            date_acquired_month=r[2],
            date_acquired_year=r[3],
            tag_id=r[4],
            status=r[5],
        )
        for r in rows
    ]

def create_item(name: str, month: int, year: int,
                tag_id: Optional[int], status: str = "IN_STORAGE") -> Item:
    now = datetime.utcnow().isoformat()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO items
        (name, date_acquired_month, date_acquired_year, tag_id, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (name, month, year, tag_id, status, now, now))
    conn.commit()
    item_id = cur.lastrowid
    conn.close()
    return Item(
        id=item_id,
        name=name,
        date_acquired_month=month,
        date_acquired_year=year,
        tag_id=tag_id,
        status=status,
    )

def update_item_status(item_id: int, status: str):
    now = datetime.utcnow().isoformat()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE items
        SET status = ?, updated_at = ?
        WHERE id = ?
    """, (status, now, item_id))
    conn.commit()
    conn.close()

def delete_item(item_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
