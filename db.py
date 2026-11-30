import os
import sqlite3
import sys
from contextlib import closing
from datetime import datetime


SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at  TEXT NOT NULL,
    method      TEXT NOT NULL,
    source      TEXT NOT NULL,      -- 'manual' or 'excel'
    var_names   TEXT NOT NULL,      -- e.g. 'k,a,t' (v1..v4 follow this order)
    row_count   INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS results (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id      INTEGER NOT NULL REFERENCES runs(id),
    row_no      INTEGER NOT NULL,
    v1 REAL, v2 REAL, v3 REAL, v4 REAL,
    cumulative  REAL NOT NULL,
    rate        REAL NOT NULL
);
CREATE VIEW IF NOT EXISTS history AS
SELECT r.created_at, r.method, r.source, r.var_names,
       x.row_no, x.v1, x.v2, x.v3, x.v4, x.cumulative, x.rate
FROM results x JOIN runs r ON r.id = x.run_id
ORDER BY r.id DESC, x.row_no;
"""


def app_dir():

    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def save_run(path, method, source, names, columns, results):

    with closing(sqlite3.connect(path)) as con:
        con.executescript(SCHEMA)
        with con:
            cur = con.execute(
                "INSERT INTO runs (created_at, method, source, var_names, row_count) "
                "VALUES (?, ?, ?, ?, ?)",
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), method, source,
                 ",".join(names), len(results)),
            )
            run_id = cur.lastrowid
            rows = []
            for idx, (I, i) in enumerate(results):
                vals = [columns[n][idx] for n in names]
                vals += [None] * (4 - len(vals))
                rows.append((run_id, idx + 1, *vals, I, i))
            con.executemany(
                "INSERT INTO results (run_id, row_no, v1, v2, v3, v4, cumulative, rate) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                rows,
            )
    return run_id
