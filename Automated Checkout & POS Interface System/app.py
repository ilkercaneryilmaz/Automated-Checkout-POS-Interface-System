import logging
import sqlite3
from flask import Flask, render_template, request, jsonify, redirect, url_for, session

logging.basicConfig(
    filename='log.txt',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)

app = Flask(__name__)
app.secret_key = "gizli_anahtar"
sepet = {}

def get_db_connection():
    conn = sqlite3.connect("market.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/giris", methods=["GET", "POST"])
def kullanici_giris():
    if request.method == "POST":
        telefon = request.form["telefon"]
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM kullanicilar WHERE phone = ?", (telefon,)).fetchone()
        conn.close()
        if user:
            session["kullanici"] = telefon
            return redirect("/")
        return "Telefon numarası kayıtlı değil!", 400
    return render_template("kullanici_login.html")

@app.route("/cikis")
def kullanici_cikis():
    session.pop("kullanici", None)
    return redirect("/giris")

@app.route("/")
def index():
    conn = get_db_connection()
    storage = conn.execute("SELECT * FROM products").fetchall()
    conn.close()
    return render_template("index.html", storage=storage)

@app.route("/getir", methods=["POST"])
def getir():
    urun = request.json.get("urun")
    conn = get_db_connection()
    result = conn.execute("SELECT price FROM products WHERE name = ?", (urun,)).fetchone()
    conn.close()
    if result:
        sepet[urun] = sepet.get(urun, 0) + 1
        logging.info(f"Sepete eklendi: {urun} (Toplam adet: {sepet[urun]})")
        return jsonify({"message": f"{urun} getirildi.", "sepet": sepet})
    logging.warning(f"Geçersiz ürün isteği: {urun}")
    return jsonify({"error": "Ürün bulunamadı."}), 400

@app.route("/sepet", methods=["GET"])
def sepet_gor():
    conn = get_db_connection()
    toplam = 0
    detaylar = {}
    for u, m in sepet.items():
        result = conn.execute("SELECT price FROM products WHERE name = ?", (u,)).fetchone()
        if result:
            fiyat = result["price"]
            detaylar[u] = {"adet": m, "tutar": fiyat * m}
            toplam += fiyat * m
    conn.close()
    return jsonify({"detay": detaylar, "toplam": toplam})

@app.route("/odeme", methods=["POST"])
def odemeTamamla():
    sepet_verisi = request.json.get('sepet', {})
    if not sepet_verisi:
        logging.info("Boş sepet ile ödeme yapılmak istendi.")
        return jsonify({"message": "Sepet boş!"}), 400

    conn = get_db_connection()
    toplam = 0
    detay_listesi = []

    for u, m in sepet_verisi.items():
        result = conn.execute("SELECT price FROM products WHERE name = ?", (u,)).fetchone()
        if result:
            fiyat = result["price"]
            toplam += fiyat * m
            detay_listesi.append(f"{u} x{m} = ₺{fiyat * m}")
    conn.close()

    detay_metin = " | ".join(detay_listesi)
    logging.info(f"Ödeme tamamlandı. Ürünler: {detay_metin} | Toplam Tutar: ₺{toplam}")
    sepet_verisi.clear()
    return jsonify({"message": "Ödeme tamamlandı.", "toplam": toplam})

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        kullanici = request.form["username"]
        sifre = request.form["password"]
        if kullanici == "admin" and sifre == "1234":
            session["admin"] = True
            return redirect("/admin")
        else:
            return "Hatalı giriş!", 403
    return render_template("admin_login.html")

@app.route("/admin")
def admin_panel():
    if not session.get("admin"):
        return redirect("/admin/login")
    conn = get_db_connection()
    urunler = conn.execute("SELECT * FROM products").fetchall()
    conn.close()
    return render_template("admin_panel.html", storage=urunler)

@app.route("/admin/ekle", methods=["POST"])
def admin_urun_ekle():
    if not session.get("admin"):
        return redirect("/admin/login")
    isim = request.form["isim"]
    fiyat = int(request.form["fiyat"])
    conn = get_db_connection()
    conn.execute("INSERT INTO products (name, price) VALUES (?, ?)", (isim,  fiyat))
    conn.commit()
    conn.close()
    return redirect("/admin")

@app.route("/admin/sil/<int:id>")
def admin_urun_sil(id):
    if not session.get("admin"):
        return redirect("/admin/login")
    conn = get_db_connection()
    conn.execute("DELETE FROM products WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect("/admin")

@app.route("/admin/guncelle/<int:id>", methods=["POST"])
def admin_urun_guncelle(id):
    if not session.get("admin"):
        return redirect("/admin/login")
    yeni_isim = request.form["yeni_isim"]
    yeni_fiyat = int(request.form["yeni_fiyat"])
    conn = get_db_connection()
    conn.execute("UPDATE products SET name = ?, price = ? WHERE id = ?", (yeni_isim, yeni_fiyat, id))
    conn.commit()
    conn.close()
    return redirect("/admin")

@app.route("/admin/users")
def user_list():
    if not session.get("admin"):
        return redirect("/admin/login")
    conn = get_db_connection()
    users = conn.execute("SELECT id, phone, name, is_admin FROM kullanicilar").fetchall()
    conn.close()
    return render_template("user_list.html", users=users)

@app.route("/admin/users/delete/<int:user_id>")
def delete_user(user_id):
    if not session.get("admin"):
        return redirect("/admin/login")
    conn = get_db_connection()
    conn.execute("DELETE FROM kullanicilar WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return redirect("/admin/users")

@app.route("/admin/users/edit/<int:user_id>", methods=["GET", "POST"])
def edit_user(user_id):
    if not session.get("admin"):
        return redirect("/admin/login")
    conn = get_db_connection()
    if request.method == "POST":    
        name = request.form["name"]
        phone = request.form["phone"]
        is_admin = 1 if "is_admin" in request.form else 0
        conn.execute("UPDATE kullanicilar SET name=?, phone=?, is_admin=? WHERE id=?", (name, phone, is_admin, user_id))
        conn.commit()
        conn.close()
        return redirect("/admin/users")
    else:
        user = conn.execute("SELECT id, phone, name, is_admin FROM kullanicilar WHERE id = ?", (user_id,)).fetchone()
        conn.close()
        return render_template("edit_user.html", user=user)

@app.route("/admin/users/ekle", methods=["GET", "POST"])
def add_user():
    if not session.get("admin"):
        return redirect("/admin/login")
    if request.method == "POST":
        name = request.form["name"]
        phone = request.form["phone"]
        is_admin = 1 if "is_admin" in request.form else 0
        conn = get_db_connection()
        conn.execute("INSERT INTO kullanicilar (name, phone, is_admin) VALUES (?, ?, ?)", (name, phone, is_admin))
        conn.commit()
        conn.close()
        return redirect("/admin/users")
    return render_template("add_user.html")

if __name__ == "__main__":
    app.run(debug=True)
