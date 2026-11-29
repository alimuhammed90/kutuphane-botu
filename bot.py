
import discord
from discord import app_commands
from discord.ext import commands
import sqlite3
import random

from config import TOKEN, GUILD_ID

intents = discord.Intents.default()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

# Kitap komut grubu
kitap = app_commands.Group(
    name="kitap",
    description="Kitap arama komutları"
)


# YAZARA GÖRE KİTAP GÖSTER
@kitap.command(
    name="goster",
    description="Bir yazarın en popüler 3 kitabını gösterir"
)
@app_commands.describe(
    yazar="Aramak istediğiniz yazarın adı"
)
async def goster(interaction: discord.Interaction, yazar: str):

    baglanti = sqlite3.connect("kutuphane.db")
    imlec = baglanti.cursor()

    imlec.execute("""
        SELECT Kitap_Adi, Yazar, Yayim_Yili, Puan, Oy_Sayisi
        FROM Kitaplar
        WHERE Yazar LIKE ?
        ORDER BY COALESCE(Oy_Sayisi, 0) DESC
        LIMIT 3
    """, (f"%{yazar}%",))

    kitaplar = imlec.fetchall()
    baglanti.close()

    if not kitaplar:
        await interaction.response.send_message(
            f"'{yazar}' adlı yazar için kitap bulunamadı.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title=f"📚 {yazar} - Kitapları",
        description="En popüler 3 kitap",
        color=discord.Color.blue()
    )

    for sira, kitap_bilgisi in enumerate(kitaplar, start=1):
        ad, yazar_adi, yil, puan, oy = kitap_bilgisi

        embed.add_field(
            name=f"{sira}. {ad}",
            value=(
                f"**Yazar:** {yazar_adi or 'Bilinmiyor'}\n"
                f"**Yayın yılı:** {yil if yil is not None else 'Bilinmiyor'}\n"
                f"**Puan:** {puan if puan is not None else 'Bilinmiyor'}\n"
                f"**Oy sayısı:** {oy if oy is not None else 0}"
            ),
            inline=False
        )

    await interaction.response.send_message(embed=embed)


# RASTGELE KİTAP
@kitap.command(
    name="rastgele",
    description="Rastgele bir kitap önerir"
)
async def rastgele(interaction: discord.Interaction):

    baglanti = sqlite3.connect("kutuphane.db")
    imlec = baglanti.cursor()

    imlec.execute("""
        SELECT Kitap_Adi, Yazar, Yayim_Yili, Puan, Oy_Sayisi
        FROM Kitaplar
        ORDER BY RANDOM()
        LIMIT 1
    """)

    kitap_bilgisi = imlec.fetchone()
    baglanti.close()

    if kitap_bilgisi is None:
        await interaction.response.send_message(
            "❌ Veritabanında henüz kitap bulunmuyor!",
            ephemeral=True
        )
        return

    ad, yazar, yil, puan, oy = kitap_bilgisi

    embed = discord.Embed(
        title="🎲 Rastgele Kitap Önerisi",
        description=f"📖 **{ad}**",
        color=discord.Color.green()
    )

    embed.add_field(
        name="✍️ Yazar",
        value=yazar or "Bilinmiyor",
        inline=False
    )

    embed.add_field(
        name="📅 Yayın yılı",
        value=yil if yil is not None else "Bilinmiyor",
        inline=True
    )

    embed.add_field(
        name="⭐ Puan",
        value=puan if puan is not None else "Bilinmiyor",
        inline=True
    )

    embed.add_field(
        name="🗳️ Oy sayısı",
        value=oy if oy is not None else 0,
        inline=True
    )

    embed.set_footer(
        text="Kütüphane Botu • İyi okumalar!"
    )

    await interaction.response.send_message(embed=embed)


# KİTAP ARAMA
@kitap.command(
    name="ara",
    description="Kitap adına göre arama yapar"
)
@app_commands.describe(
    kitap_adi="Aramak istediğiniz kitabın adı"
)
async def ara(interaction: discord.Interaction, kitap_adi: str):

    baglanti = sqlite3.connect("kutuphane.db")
    imlec = baglanti.cursor()

    imlec.execute("""
        SELECT Kitap_Adi, Yazar, Yayim_Yili, Puan, Oy_Sayisi
        FROM Kitaplar
        WHERE Kitap_Adi LIKE ?
        ORDER BY COALESCE(Oy_Sayisi, 0) DESC
        LIMIT 5
    """, (f"%{kitap_adi}%",))

    kitaplar = imlec.fetchall()
    baglanti.close()

    if not kitaplar:
        await interaction.response.send_message(
            f"❌ '{kitap_adi}' adına ait kitap bulunamadı.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title=f"🔎 Kitap Arama: {kitap_adi}",
        description=f"Toplam {len(kitaplar)} sonuç gösteriliyor.",
        color=discord.Color.blue()
    )

    for sira, kitap_bilgisi in enumerate(kitaplar, start=1):
        ad, yazar, yil, puan, oy = kitap_bilgisi

        embed.add_field(
            name=f"📖 {sira}. {ad}",
            value=(
                f"✍️ **Yazar:** {yazar or 'Bilinmiyor'}\n"
                f"📅 **Yıl:** {yil if yil is not None else 'Bilinmiyor'}\n"
                f"⭐ **Puan:** {puan if puan is not None else 'Bilinmiyor'}"
            ),
            inline=False
        )

    await interaction.response.send_message(embed=embed)


# YENİ: KİTAP ÖNER
@kitap.command(
    name="oner",
    description="Sana yüksek puanlı bir kitap önerir"
)
async def oner(interaction: discord.Interaction):

    baglanti = sqlite3.connect("kutuphane.db")
    imlec = baglanti.cursor()

    imlec.execute("""
        SELECT Kitap_Adi, Yazar, Yayim_Yili, Puan, Oy_Sayisi
        FROM Kitaplar
        WHERE Puan IS NOT NULL
        ORDER BY Puan DESC, COALESCE(Oy_Sayisi, 0) DESC
        LIMIT 20
    """)

    kitaplar = imlec.fetchall()
    baglanti.close()

    if not kitaplar:
        await interaction.response.send_message(
            "❌ Öneri yapabilmek için veritabanında puanlı kitap bulunamadı!",
            ephemeral=True
        )
        return

    # En yüksek puanlı 20 kitap arasından rastgele seçim
    secilen = random.choice(kitaplar)

    ad, yazar, yil, puan, oy = secilen

    embed = discord.Embed(
        title="✨ Sana Özel Kitap Önerisi",
        description=f"📖 **{ad}**",
        color=discord.Color.gold()
    )

    embed.add_field(
        name="✍️ Yazar",
        value=yazar or "Bilinmiyor",
        inline=False
    )

    embed.add_field(
        name="📅 Yayın yılı",
        value=yil if yil is not None else "Bilinmiyor",
        inline=True
    )

    embed.add_field(
        name="⭐ Kitap puanı",
        value=f"{puan}/5",
        inline=True
    )

    embed.add_field(
        name="🗳️ Oy sayısı",
        value=oy if oy is not None else 0,
        inline=True
    )

    embed.set_footer(
        text="Kütüphane Botu • Keyifli okumalar! 📚"
    )

    await interaction.response.send_message(embed=embed)


# BOT HAZIR OLDUĞUNDA
@bot.event
async def on_ready():

    print(f"{bot.user} olarak giriş yapıldı!")

    try:
        guild = discord.Object(id=GUILD_ID)

        bot.tree.copy_global_to(guild=guild)

        synced = await bot.tree.sync(guild=guild)

        print(f"{len(synced)} komut senkronize edildi!")

    except Exception as e:
        print(f"Komut senkronizasyon hatası: {e}")


# KOMUT GRUBUNU EKLE
bot.tree.add_command(kitap)

print("Kitap grubundaki komutlar:")

for komut in kitap.commands:
    print(komut.name)


# BOTU BAŞLAT
bot.run(TOKEN)
