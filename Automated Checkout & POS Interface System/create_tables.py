import sqlite3

conn = sqlite3.connect("market.db")
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price INTEGER NOT NULL
)
''')

c.execute('''
CREATE TABLE IF NOT EXISTS kullanicilar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone TEXT NOT NULL UNIQUE,
    name TEXT,
    is_admin INTEGER DEFAULT 0
)
''')

conn.commit()
conn.close()

print("Tablolar oluşturuldu veya zaten mevcut.")
