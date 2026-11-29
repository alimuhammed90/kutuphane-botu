
import sqlite3
import csv
import os

# Veritabanini olustur
baglanti = sqlite3.connect("kutuphane.db")
imlec = baglanti.cursor()

# Kitaplar tablosu
imlec.execute("""
CREATE TABLE IF NOT EXISTS Kitaplar (
    Kitap_ID INTEGER PRIMARY KEY,
    Kitap_Adi TEXT,
    Yazar TEXT,
    Yayim_Yili INTEGER,
    Puan REAL,
    Oy_Sayisi INTEGER
)
""")

# CSV dosyasini oku
if not os.path.exists("books.csv"):
    print("HATA: books.csv dosyasi bulunamadi!")
else:
    with open("books.csv", "r", encoding="utf-8-sig", newline="") as dosya:
        okuyucu = csv.DictReader(dosya)

        for satir in okuyucu:
            imlec.execute("""
                INSERT OR IGNORE INTO Kitaplar
                (Kitap_ID, Kitap_Adi, Yazar, Yayim_Yili, Puan, Oy_Sayisi)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                int(satir["book_id"]),
                satir["title"],
                satir["authors"],
                int(float(satir["original_publication_year"]))
                    if satir["original_publication_year"] else None,
                float(satir["average_rating"])
                    if satir["average_rating"] else None,
                int(satir["ratings_count"])
                    if satir["ratings_count"] else None
            ))

    baglanti.commit()

    imlec.execute("SELECT COUNT(*) FROM Kitaplar")
    print("Veritabani basariyla olusturuldu!")
    print("Kitap sayisi:", imlec.fetchone()[0])

baglanti.close()
