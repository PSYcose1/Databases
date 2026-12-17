from pathlib import Path
import random
import sqlite3

DB_PATH = Path("data/database.sqlite")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

if DB_PATH.exists():
    DB_PATH.unlink()

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("PRAGMA foreign_keys = ON;")
cur.execute("PRAGMA journal_mode = WAL;")
cur.execute("PRAGMA synchronous = NORMAL;")

cur.executescript("""
CREATE TABLE devices_allowed (
    device TEXT PRIMARY KEY
);

CREATE TABLE modes_allowed (
    mode TEXT PRIMARY KEY
);

CREATE TABLE measurements (
    meas_id INTEGER PRIMARY KEY,
    exp_year INTEGER NOT NULL,
    temp_k REAL,
    signal_mv REAL,
    device TEXT REFERENCES devices_allowed(device),
    mode TEXT REFERENCES modes_allowed(mode),
    quality_flag TEXT NOT NULL
);
""")

devices = ["Spectrometer_A", "Detector_B", "Interferometer_C", "Cryostat_D"]
modes = ["CW", "Pulsed", "Sweep", "LockIn"]
flags = ["valid", "noisy", "outlier"]

cur.executemany("INSERT INTO devices_allowed(device) VALUES (?)", [(d,) for d in devices])
cur.executemany("INSERT INTO modes_allowed(mode) VALUES (?)", [(m,) for m in modes])

rng = random.Random(42)
total_rows = 1_000_000
batch_size = 50_000
batch = []

for meas_id in range(1, total_rows + 1):
    year = rng.randint(2016, 2025)
    temp_k = None if rng.random() < 0.03 else round(rng.uniform(4.2, 320.0), 2)
    signal_mv = None if rng.random() < 0.05 else round(abs(rng.gauss(120.0, 45.0)), 3)
    device = None if rng.random() < 0.01 else rng.choice(devices)
    mode = None if rng.random() < 0.01 else rng.choice(modes)
    flag = rng.choice(flags)

    batch.append((meas_id, year, temp_k, signal_mv, device, mode, flag))

    if len(batch) == batch_size:
        cur.executemany(
            """
            INSERT INTO measurements (meas_id, exp_year, temp_k, signal_mv, device, mode, quality_flag)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            batch,
        )
        conn.commit()
        batch.clear()

cur.executescript("""
CREATE INDEX idx_meas_year_device ON measurements (exp_year, device);
CREATE INDEX idx_meas_mode_flag ON measurements (mode, quality_flag);
""")

conn.commit()
conn.close()
print("Готово: база data/database.sqlite создана (1 000 000 записей).")