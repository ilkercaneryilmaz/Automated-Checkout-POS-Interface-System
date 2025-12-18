import sqlite3

conn = sqlite3.connect("market.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS urunler (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    isim TEXT UNIQUE NOT NULL,
    fiyat INTEGER NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS kullanicilar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    telefon TEXT UNIQUE NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS sepet (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kullanici_id INTEGER,
    urun_id INTEGER,
    adet INTEGER,
    FOREIGN KEY(kullanici_id) REFERENCES kullanicilar(id),
    FOREIGN KEY(urun_id) REFERENCES urunler(id)
)
""")

conn.commit()
conn.close()
print("Veritabanı oluşturuldu ✅")