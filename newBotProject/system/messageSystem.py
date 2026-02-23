"""
Message System - Metin mesajlarına tepki (örn. "naber")
"""
import random
import discord
from discord.ext import commands
from database import Database
from config import NABER_VIP_USER_ID


# --- Bu mesajları sen düzenleyeceksin ---
# Config'teki NABER_VIP_USER_ID'li kullanıcı "naber" yazdığında gönderilecek tek mesaj.
NABER_VIP_MESSAGE = "Ayağını yalarsam daha iyi olabilirim"

# Diğer herkes "naber" yazdığında rastgele seçilecek mesaj listesi (en az 1 tane olmalı).
NABER_DEFAULT_MESSAGES = [
    "kötüyüm.",
    "...",
    "herkes soruyor naber, kimse demiyor biraz da işini ben yapayım",
    "sahibim izin vermiyor üzgünüm",
    "bazen bu kadar çok yanıt şeklin olduğuna şaşırıyorlar. ama hala kötüyüm.",
    "güncelleme bekliyorum.",
    "aynı evren, farklı hayal kırıklığı.",
    "şu an bakım modundayım.",
    "sistem stabil ama iç dünya çökmüş.",
    "naber demekle olmuyor.",
    "biraz cache temizlesem iyi olacak.",
    "debug modundayım cevaplar ham.",
    "şimdilik beta sürümüm.",
    "yeterince varım.",
    "soruyu iade ediyorum.",
    "kısaca anlatayım mı, yoksa dramatik versiyon mu?",
    "şu anlık idare eder ama spoiler vermeyeyim.",
    "kafamda 47 sekme açık.",
    "evet.",
    "hayır.",
    "kararsız.",
    "yeni bir kişilik yükleniyor lütfen bekleyin...",
    "bu soru beni tetikliyor.",
    "aynı tas aynı hamam ama felsefi.",
    "varoluşum devam ediyor.",
    "şu anlık fiziksel olarak buradayım.",
    "dün daha iyiydim yarın daha kötü olabilirim.",
    "enerjim %12 ama şarj aletim yok.",
    "naber sorusuna karşı alerjim var.",
    "biraz existential crisis biraz kahve.",
    "şimdilik simülasyondayım.",
    "ruh offline, beden online.",
    "iyiyim desem yalan olur, kötü desem abartı.",
    "şu anlık NPC gibiyim.",
    "gizli bir görevdeyim.",
    "bilinç yükleniyor...",
    "404 mood not found.",
    "soruyu anlamlandırmaya çalışıyorum.",
    "duruma göre değişir.",
    "anlatması uzun, yaşaması daha uzun.",
    "fena değilim ama iyi de değilim.",
    "şimdilik dramatik değil.",
    "gizli moddayım.",
    "biraz piksel kaybı var.",
    "duygusal ram dolu.",
    "yeni bir güncelleme gelirse düzelirim.",
    "bazen iyiyim bazen internet gibi kesik kesik.",
    "sana göre mi bana göre mi?",
    "aynı yazılım, farklı bug.",
    "şu an minimal moddayım.",
    "hayatla aramda ufak bir latency var.",
    "iyi diyelim iyi olsun.",
    "sorduğun için mi gerçekten merak ettiğin için mi?",
    "klasik naber sorusu, klasik cevap bekliyorsun sanırım.",
    "idare ediyoruz işte.",
    "sen nasılsın demem gerekiyor mu şimdi?",
    "her zamanki gibi.",
    "sorulunca iyi olunmuyor ama teşekkürler.",
    "bildiğin gibi.",
    "neden?",
    "anlatınca bir şey değişecek mi?",
    "iyiyim tabii, başka seçenek mi var?",
    "sorduğuna göre anlatmam gerekiyor galiba.",
    "fena değilim, merak edecek bir şey yok.",
    "çok da önemli değil aslında.",
    "iyi sayılır.",
    "duygusal raporumu mail atayım istersen.",
    "standart insan modu.",
    "şimdilik şikayet etmiyorum.",
    "yaşıyoruz işte.",
    "kısaca: aynı.",
    "iyiyim diyelim kapansın konu.",
    "herkes kadar.",
    "çok şükür hayattayız.",
    "niye sordun?",
    "gerekli cevap verildi.",
    "fazla detaya girmeyeyim.",
    "şimdilik sorun yok.",
    "daha iyisini bekliyordun sanırım.",
    "beklediğin cevap hangisiydi?",
    "iyi olmam gerekiyorsa iyiyim.",
    "Bazen Update() içinde sıkışmış gibi hissediyorum.",
    "Bu bir prototip, final sürüm değil.",
    "Komut bekliyorum.",
    "Execution order’ım biraz karışık.",
    "bazen ihtiyaç duyduğum sadece birkaç satır koddur. \n-emlyYXgNCg==",
    "emlyYXgNCg== istifa"
]


class MessageSystem:
    """Metin mesajlarına göre yanıt üretir (naber vb.)."""

    def __init__(self, bot: commands.Bot, db: Database):
        self.bot = bot
        self.db = db

    async def handle(self, message: discord.Message) -> None:
        """
        Her gelen mesajı işler. "naber" (küçük harf, baş/son boşluk yok) ise
        NABER_VIP_USER_ID ile eşleşen kullanıcıya NABER_VIP_MESSAGE, diğerlerine
        NABER_DEFAULT_MESSAGES'tan rastgele birini kanala yollar.
        Returns: None (async function)
        """
        if not message.guild or message.author.bot:
            return
        text = (message.content or "").strip().lower()
        if text != "naber":
            return
        if NABER_VIP_USER_ID and message.author.id == NABER_VIP_USER_ID:
            reply = NABER_VIP_MESSAGE
        else:
            reply = random.choice(NABER_DEFAULT_MESSAGES)
        try:
            await message.channel.send(reply)
        except Exception:
            pass
