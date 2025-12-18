import sqlite3

conn = sqlite3.connect("market.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price INTEGER NOT NULL
)
""")

urunler = [
    ("Ekmek", 10),
    ("Simit", 20),
    ("Makarna", 30),
    ("Peynir(1kg)", 230)
]

cursor.executemany("INSERT INTO products (name, price) VALUES (?, ?)", urunler)

conn.commit()
conn.close()

print("Veritabanı ve ürünler oluşturuldu ✅")
