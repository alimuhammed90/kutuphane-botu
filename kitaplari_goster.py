import sqlite3

baglanti = sqlite3.connect("kutuphane.db")
imlec = baglanti.cursor()

imlec.execute("""
SELECT Kitap_ID, Kitap_Adi, Yazar, Yayim_Yili
FROM Kitaplar
LIMIT 20
""")

kitaplar = imlec.fetchall()

for kitap in kitaplar:
    print(kitap)

baglanti.close()
