"""
Help Cog - Kategorize yardım komutu
"""
import discord
from discord import app_commands
from discord.ext import commands
from database import Database
from system.discordSystem import DiscordMessenger


# Kategoriler ve komutlar: (slash_adi, açıklama)
HELP_CATEGORIES = [
    (
        "👤 Oyuncu — Karakter & Oyun",
        [
            ("/karakter_kayit", "Karakter kaydı yapar (isim, ırk, sınıf, zanaat, açıklama, özellik, kullanıcı adı)."),
            ("/karakterim", "Kayıtlı karakterinizin detaylarını gösterir (ID, ırk, sınıf, zanaat, açıklama, yetenekler, XP, statlar)."),
            ("/yetenek_agaci", "Karakterinizin yetenek ağacını gösterir (karakter, ırk ve sınıf yetenekleri)."),
            ("/envanter", "Karakterinizin envanterini listeler."),
            ("/esya_kullan", "Bir eşyayı kullanır (envanterden 1 adet düşer). Eşya ismi veya ID girin."),
            ("/yetenek_ac", "XP ve blocked yetenek koşullarına göre bir yetenek açar. Yetenek ismi veya ID girin."),
        ],
    ),
    (
        "🛠️ Admin — Veritabanı",
        [
            ("/veritabani_olustur", "Veritabanı tablolarını oluşturur."),
            ("/veritabani_test", "Veritabanı bağlantısını ve tabloları test eder (geçici)."),
        ],
    ),
    (
        "🏛️ Admin — Irk",
        [
            ("/irk_ekle", "Yeni ırk ekler (isim, açıklama, base statlar)."),
            ("/irk_sil", "Irk siler (isim veya ID)."),
            ("/irk_yetenek_ekle", "Irka yetenek ekler."),
            ("/irk_yetenek_sil", "Irktan yetenek kaldırır."),
            ("/irk_listele", "Tüm ırkları listeler."),
            ("/irk_goster", "Irk detaylarını gösterir (isim veya ID)."),
        ],
    ),
    (
        "⚔️ Admin — Sınıf",
        [
            ("/sinif_ekle", "Yeni sınıf ekler (isim, açıklama)."),
            ("/sinif_sil", "Sınıf siler (isim veya ID)."),
            ("/sinif_yetenek_ekle", "Sınıf–yetenek tablosuna ekler (opsiyonel blocked yetenek)."),
            ("/sinif_yetenek_sil", "Sınıf–yetenek tablosundan kaldırır."),
            ("/sinif_listele", "Tüm sınıfları listeler."),
            ("/sinif_goster", "Sınıf detaylarını gösterir (isim veya ID)."),
        ],
    ),
    (
        "🎯 Admin — Yetenek",
        [
            ("/yetenek_ekle", "Yeni yetenek ekler (isim, açıklama, min/max version, XP)."),
            ("/yetenek_sil", "Yetenek siler (isim veya ID)."),
            ("/yetenek_listele", "Tüm yetenekleri listeler."),
            ("/yetenek_goster", "Yetenek detaylarını gösterir (isim veya ID)."),
        ],
    ),
    (
        "📦 Admin — Eşya",
        [
            ("/esya_ekle", "Yeni eşya ekler (isim, açıklama)."),
            ("/esya_sil", "Eşya siler (isim veya ID)."),
            ("/esya_yetenek_ekle", "Eşya–yetenek tablosuna ekler."),
            ("/esya_yetenek_sil", "Eşya–yetenek tablosundan kaldırır."),
            ("/esya_listele", "Tüm eşyaları listeler."),
            ("/esya_goster", "Eşya detaylarını gösterir (isim veya ID)."),
        ],
    ),
    (
        "🔧 Admin — Zanaat",
        [
            ("/zanaat_ekle", "Yeni zanaat ekler (isim)."),
            ("/zanaat_sil", "Zanaat siler (isim veya ID)."),
            ("/zanaat_listele", "Tüm zanaatları listeler."),
            ("/zanaat_goster", "Zanaat detaylarını gösterir (isim veya ID)."),
        ],
    ),
    (
        "👥 Admin — Karakter & Kullanıcı",
        [
            ("/karakter_yetenek_ekle", "Karakter–yetenek tablosuna ekler."),
            ("/karakter_yetenek_sil", "Karakter–yetenek tablosundan kaldırır."),
            ("/karakter_listele", "Tüm karakterleri listeler."),
            ("/kullanici_listele", "Tüm kullanıcıları listeler."),
            ("/karakter_goster", "Karakter detaylarını gösterir (isim veya ID)."),
            ("/kullanici_goster", "Kullanıcı detaylarını gösterir (ID)."),
            ("/karakter_odulu_ver", "Karaktere XP veya stat verir / geri alır (pozitif: ekle, negatif: geri al)."),
            ("/admin_envanter", "Oyuncuya eşya verir veya envanterden eşya siler (Ver/Sil, karakter, eşya, adet)."),
        ],
    ),
]


class HelpCog(commands.Cog):
    """Yardım komutu — tüm slash komutları kategorize listeler."""

    def __init__(self, bot: commands.Bot, db: Database):
        self.bot = bot
        self.db = db
        self.messenger = DiscordMessenger(bot)

    @app_commands.command(name="yardim", description="Tüm komutları kategorilere göre listeler")
    async def help_command(self, interaction: discord.Interaction):
        """
        Slash command: kategorize help embed gösterir.
        """
        await interaction.response.defer(ephemeral=True)

        fields = []
        for category_name, commands_list in HELP_CATEGORIES:
            lines = [f"• **{name}** — {desc}" for name, desc in commands_list]
            value = "\n".join(lines)
            if len(value) > 1024:
                value = value[:1020] + "\n…"
            fields.append({"name": category_name, "value": value, "inline": False})

        embed = self.messenger.create_embed(
            title="📚 Komut Listesi",
            description="Slash komutlar kategorilere göre aşağıda listelenmiştir. Admin komutları yalnızca yetkili kullanıcılar tarafından kullanılabilir.",
            color=0x9B59B6,
            fields=fields,
            footer="Bir komutu kullanmak için Discord'un slash (/) önerilerinden seçin."
        )
        await interaction.followup.send(embed=embed, ephemeral=True)


async def setup(bot: commands.Bot, db: Database):
    """Help cog'u bot'a ekler."""
    await bot.add_cog(HelpCog(bot, db))
