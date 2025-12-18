import sqlite3

conn = sqlite3.connect("market.db")
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    price REAL NOT NULL
)
""")

urunler = {
    ("Ekmek", 10),
    ("Simit", 20),
    ("Tost Ekmeği", 45),
    ("Makarna", 30),
    ("Peynir(1kg)", 230),
    ("Patates(1kg)", 35),
    ("Soğan(1kg)", 15),
    ("Limon(1kg)", 80),
    ("Domates(1kg)", 40),
    ("Zeytin(1kg)", 440),
    ("Çay(1kg)", 232),
    ("Süt", 42),
    ("Yumurta (10'lu)", 95),
    ("Un (1kg)", 30),
    ("Beyaz Şeker(1kg)", 40),
    ("Kola(2.5L)", 70),
    ("Meyve Suyu (1L)", 50),
    ("Su (1.5L)", 25),
    ("Cips", 50),
    ("Dondurma", 20),
    ("Çikolata", 40),
    ("Mısır Geveriği", 100),
    ("Fıstık Ezmesi", 210),
    ("Tuz(1kg)", 57),
    ("Pizza(25cm)", 200),
    ("Kıyma(500gr)", 275),
    ("Yogurt(1kg)", 57)
}

for name, price in urunler:
    try:
        c.execute("INSERT INTO products (name, price) VALUES (?, ?)", (name, price))
    except sqlite3.IntegrityError:
        print(f"⚠️ '{name}' zaten ekli, atlandı.")

conn.commit()
conn.close()

print("✅ Veritabanı güncellendi. Yeni ürünler eklendi (var olanlar atlandı).")