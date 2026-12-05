
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "revenue.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.executescript("""
CREATE TABLE IF NOT EXISTS platforms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform_name TEXT NOT NULL UNIQUE,
    revenue_model TEXT,
    account_name TEXT,
    connection_status TEXT DEFAULT 'not_connected',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS content_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    age_group TEXT,
    category TEXT,
    content_type TEXT,
    target_platform TEXT,
    file_path TEXT,
    status TEXT DEFAULT 'draft',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS revenue_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform_name TEXT NOT NULL,
    revenue_type TEXT,
    gross_revenue REAL DEFAULT 0,
    expense REAL DEFAULT 0,
    net_profit REAL DEFAULT 0,
    record_date TEXT NOT NULL,
    memo TEXT
);

CREATE TABLE IF NOT EXISTS traffic_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform_name TEXT NOT NULL,
    metric_date TEXT NOT NULL,
    views INTEGER DEFAULT 0,
    visitors INTEGER DEFAULT 0,
    clicks INTEGER DEFAULT 0,
    conversions INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS affiliate_products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT NOT NULL,
    affiliate_platform TEXT,
    affiliate_url TEXT,
    commission_rate REAL DEFAULT 0,
    status TEXT DEFAULT 'research'
);
""")

platforms = [
    ("Naver Blog", "AdPost"),
    ("Google AdSense", "Website Ads"),
    ("Coupang Partners", "Affiliate"),
    ("YouTube", "Video Ads"),
    ("Instagram", "Brand Collaboration"),
]

for name, model in platforms:
    cur.execute("""
        INSERT OR IGNORE INTO platforms
        (platform_name, revenue_model)
        VALUES (?, ?)
    """, (name, model))

conn.commit()

print("================================")
print("LUCKY7VEN REVENUE DATABASE")
print("================================")
print("Database:", DB_PATH)
print("Tables:")

cur.execute("""
    SELECT name FROM sqlite_master
    WHERE type='table' ORDER BY name
""")

for row in cur.fetchall():
    print("-", row[0])

print("Platform records:", cur.execute(
    "SELECT COUNT(*) FROM platforms"
).fetchone()[0])

conn.close()
print("DATABASE INITIALIZATION COMPLETE")
