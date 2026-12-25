import sqlite3

conn = sqlite3.connect('marketplace.db')
c = conn.cursor()
c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
tables = [row[0] for row in c.fetchall()]
print("Tables found:", tables)

for t in sorted(tables):
    c.execute(f"PRAGMA table_info({t});")
    cols = [(col[1], col[2], 'PK' if col[5] else '', 'NOT NULL' if col[3] else '') for col in c.fetchall()]
    print(f"\n--- {t} ---")
    for name, dtype, pk, nn in cols:
        print(f"  {name:20} {dtype:15} {pk:5} {nn}")

    c.execute(f"PRAGMA foreign_key_list({t});")
    fks = c.fetchall()
    if fks:
        print("  Foreign Keys:")
        for fk in fks:
            print(f"    {fk[3]} -> {fk[2]}({fk[4]})")

conn.close()
