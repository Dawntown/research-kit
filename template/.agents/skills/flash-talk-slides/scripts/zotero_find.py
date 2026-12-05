#!/usr/bin/env python3
"""Look up a paper in the local Zotero library, read-only.

Usage:
    zotero_find.py --title "spatial transcriptomics foundation"
    zotero_find.py --doi 10.64898/2026.08.01.742217
    zotero_find.py --key 3QF6Y9AU          # resolve one item in full
    zotero_find.py --recent 20             # newest items

Prints a JSON object. Never writes to the library: the database is opened
read-only, and if Zotero is running the file is copied first so a locked or
WAL-active database cannot be disturbed.
"""

import argparse
import json
import os
import shutil
import sqlite3
import sys
import tempfile

DEFAULT_DB = os.path.expanduser("~/Zotero/zotero.sqlite")

# Item types that are not bibliographic records.
SKIP_TYPES = ("attachment", "note", "annotation")


def connect(db_path):
    """Open read-only, copying first if the live file is locked."""
    if not os.path.exists(db_path):
        sys.exit(f"Zotero database not found: {db_path}")

    try:
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        con.execute("select 1 from items limit 1").fetchone()
        return con
    except sqlite3.Error:
        pass

    # Zotero holds a write lock while running; work from a snapshot instead.
    tmp = os.path.join(tempfile.mkdtemp(prefix="zotero-ro-"), "zotero.sqlite")
    shutil.copy2(db_path, tmp)
    for suffix in ("-wal", "-shm"):
        if os.path.exists(db_path + suffix):
            shutil.copy2(db_path + suffix, tmp + suffix)
    return sqlite3.connect(f"file:{tmp}?mode=ro", uri=True)


def field_map(con):
    return {r[0]: r[1] for r in con.execute("select fieldName, fieldID from fields")}


def fetch(con, where, params, limit):
    """Return items matching `where`, with their common fields."""
    fm = field_map(con)
    wanted = [k for k in ("title", "DOI", "date", "publicationTitle") if k in fm]

    sql = f"""
        select i.key, i.itemID, it.typeName
        from items i
        join itemTypes it on it.itemTypeID = i.itemTypeID
        where it.typeName not in ({','.join('?' * len(SKIP_TYPES))})
          and {where}
        order by i.dateAdded desc
        limit ?
    """
    rows = list(con.execute(sql, (*SKIP_TYPES, *params, limit)))
    if not rows:
        return []

    out = []
    for key, item_id, type_name in rows:
        rec = {"key": key, "item_type": type_name}
        for name, fid in fm.items():
            if name not in wanted:
                continue
            r = con.execute(
                """select v.value from itemData d
                   join itemDataValues v on v.valueID = d.valueID
                   where d.itemID = ? and d.fieldID = ?""",
                (item_id, fid),
            ).fetchone()
            if r:
                rec[name] = r[0]

        # Creators, in order.
        cr = list(
            con.execute(
                """select c.lastName, c.firstName from itemCreators ic
                   join creators c on c.creatorID = ic.creatorID
                   where ic.itemID = ? order by ic.orderIndex""",
                (item_id,),
            )
        )
        if cr:
            rec["creators"] = [
                ", ".join(p for p in (ln, fn) if p) for ln, fn in cr
            ]

        # Child notes, as a count rather than content.
        n = con.execute(
            """select count(*) from itemNotes n
               join items i2 on i2.itemID = n.parentItemID
               where i2.itemID = ?""",
            (item_id,),
        ).fetchone()
        rec["child_notes"] = n[0] if n else 0
        rec["select_uri"] = f"zotero://select/library/items/{key}"
        out.append(rec)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DEFAULT_DB)
    ap.add_argument("--title")
    ap.add_argument("--doi")
    ap.add_argument("--key")
    ap.add_argument("--recent", type=int)
    ap.add_argument("--limit", type=int, default=5)
    args = ap.parse_args()

    con = connect(args.db)

    if args.key:
        result = fetch(con, "i.key = ?", [args.key], 1)
    elif args.doi:
        fm = field_map(con)
        if "DOI" not in fm:
            sys.exit("No DOI field in this library schema.")
        result = fetch(
            con,
            """exists (select 1 from itemData d
                       join itemDataValues v on v.valueID = d.valueID
                       where d.itemID = i.itemID and d.fieldID = ?
                         and lower(v.value) = lower(?))""",
            [fm["DOI"], args.doi],
            args.limit,
        )
    elif args.title:
        fm = field_map(con)
        result = fetch(
            con,
            """exists (select 1 from itemData d
                       join itemDataValues v on v.valueID = d.valueID
                       where d.itemID = i.itemID and d.fieldID = ?
                         and v.value like ?)""",
            [fm["title"], f"%{args.title}%"],
            args.limit,
        )
    elif args.recent:
        result = fetch(con, "1 = 1", [], args.recent)
    else:
        ap.error("give one of --title, --doi, --key, or --recent")

    json.dump(
        {"query": {k: v for k, v in vars(args).items() if v and k != "db"},
         "count": len(result), "items": result},
        sys.stdout, indent=2, ensure_ascii=False,
    )
    print()


if __name__ == "__main__":
    main()
