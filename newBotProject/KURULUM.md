# DenetmenBot — Sunucu / Yabancı Bilgisayar Kurulum Rehberi

Bu belge, projeye dair hiçbir şeyin kurulu olmadığı bir bilgisayarda (örneğin yeni bir sunucu) projeyi sıfırdan çalıştırmak için yapılacakları adım adım anlatır.

---

## 1. Gereksinimler

- **Python 3.8 veya üzeri** (3.10+ önerilir)
- **İnternet bağlantısı** (kurulum ve bot çalışırken Discord API için)
- Proje dosyalarının bulunacağı **bir klasör** (proje kök dizini)

---

## 2. Python Kurulumu

### Windows

1. [python.org/downloads](https://www.python.org/downloads/) adresine gidin.
2. "Download Python 3.x.x" ile en güncel 3.x sürümünü indirin.
3. Kurulum sihirbazında **"Add Python to PATH"** kutusunu işaretleyin, sonra "Install Now" deyin.
4. Kurulum bitince yeni bir terminal/PowerShell açıp şunu çalıştırın:
   ```powershell
   python --version
   ```
   Örnek çıktı: `Python 3.12.x`

### Linux (Debian/Ubuntu)

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
python3 --version
```

### Linux (Fedora/RHEL)

```bash
sudo dnf install python3 python3-pip
python3 --version
```

---

## 3. Proje Klasörünü Alma

Proje dosyaları zaten bir klasörde (ör. `newBotProject`) ise o klasörü sunucuya kopyalayın.  
Git kullanıyorsanız:

```bash
git clone <depo_adresi> newBotProject
cd newBotProject
```

Klasörde en az şunlar olmalıdır:

- `main.py`
- `config.py`
- `database.py`
- `requirements.txt`
- `core/`, `cogs/`, `system/`, `controller/`, `model/`, `tools/` vb. proje dizinleri

---

## 4. Sanal Ortam (venv) Oluşturma ve Kullanma

Sanal ortam, proje bağımlılıklarını sistem Python’undan ayırır; önerilir.

### Windows (PowerShell veya CMD)

```powershell
cd C:\yol\newBotProject
python -m venv .venv
.venv\Scripts\activate
```

Komut satırında `(.venv)` görünüyorsa ortam aktiftir.

### Linux / macOS

```bash
cd /yol/newBotProject
python3 -m venv .venv
source .venv/bin/activate
```

---

## 5. Bağımlılıkları Yükleme

Sanal ortam **aktifken** proje kök dizininde:

```bash
pip install -r requirements.txt
```

Bu komut şunları yükler:

- `discord.py` (Discord API)
- `python-dotenv` (.env dosyasını okumak için)

Kurulum bittikten sonra:

```bash
pip list
```

ile paketleri kontrol edebilirsiniz.

---

## 6. Proje Çalıştırıldığında Oluşacak Klasörler

Bot ilk çalıştığında veya admin komutları kullanıldığında otomatik oluşur:

| Klasör / Dosya | Açıklama |
|----------------|----------|
| `db/`          | Veritabanı dizini (yoksa otomatik oluşturulur). |
| `db/dnd.db`    | SQLite veritabanı dosyası; `/veritabani_olustur` (veya eski adıyla initdb) çalıştırıldığında tablolar burada oluşturulur. |

Bu klasörleri elle oluşturmanız gerekmez; kod gerekirse oluşturur.

---

## 7. Botu Çalıştırma

1. `.env` dosyasının proje kökünde olduğundan ve en azından `DISCORD_TOKEN` içerdiğinden emin olun (aşağıda örnek var).
2. Sanal ortam aktifken:

```bash
python main.py
```

Windows’ta `python` yerine `py main.py` de kullanılabilir.  
Başarılı başlangıçta konsolda bot giriş mesajı ve yüklü cog’lar görünür.

---

## 8. İlk Kurulum Sonrası (Discord Tarafı)

- Botu Discord Developer Portal’da oluşturup **token** almış olmalısınız.
- Botu sunucuya **Davet (Invite)** linki ile ekleyin; gerekli izinler (mesaj okuma, slash komutlar vb.) Portal’daki OAuth2 kısmından seçilir.
- Slash komutlar bazen birkaç dakika içinde tüm sunucularda görünür; gecikme olursa sunucuyu yenilemek veya botu sunucudan çıkarıp tekrar davet etmek işe yarar.

---

# Projede Değiştirilmesi / Doldurulması Gereken Dosyalar ve Değerler

Aşağıda, **hangi dosyada hangi değerlerin** tanımlanması veya değiştirilmesi gerektiği ve **neyin nereye yazılacağı** özetlenmiştir.

---

## 1. `.env` dosyası (proje kökünde)

Bu dosya proje kök dizininde olmalıdır: `newBotProject/.env`  
**Asla** `.env` dosyasını Git’e veya başkalarıyla paylaşmayın; içinde gizli bilgiler vardır.

Oluşturma (dosya yoksa):

- Windows: Not Defteri ile ` .env` adında kaydedin veya:  
  `echo. > .env`  
  sonra içeriği düzenleyin.
- Linux/macOS: `touch .env` sonra bir metin editörüyle açın.

### Yazılması gereken değişkenler

| Değişken | Zorunlu mu? | Açıklama | Örnek |
|----------|-------------|----------|--------|
| `DISCORD_TOKEN` | **Evet** | Discord Developer Portal’dan alınan bot token. | `MTIzNDU2Nzg5...` |
| `COMMAND_PREFIX` | Hayır | Prefix komutları için (varsayılan: `!`). | `!` |
| `DATABASE_PATH` | Hayır | Veritabanı dosyasının tam yolu. Boş bırakılırsa proje içinde `db/dnd.db` kullanılır. | `C:\bot\db\dnd.db` veya boş |
| `ADMIN_ROLE_ID` | Hayır | Admin komutları için Discord rol ID’si. `0` ise sadece “Sunucuyu Yönet” yetkisi kontrol edilir. | `123456789012345678` veya `0` |
| `NABER_VIP_USER_ID` | Hayır | “Naber” komutunda özel cevap verilecek kullanıcının Discord ID’si. `0` ise kapalı. | `987654321098765432` veya `0` |

### Örnek `.env` içeriği

```env
DISCORD_TOKEN=buraya_gercek_bot_tokeninizi_yapistirin
COMMAND_PREFIX=!
ADMIN_ROLE_ID=0
NABER_VIP_USER_ID=0
```

`DATABASE_PATH` yazmazsanız veritabanı otomatik olarak proje içinde `db/dnd.db` konumunda oluşturulur.

---

## 2. `config.py` (opsiyonel değişiklikler)

Çoğu ayar `.env` üzerinden okunur. Aşağıdakiler **kod içi varsayılanlar**dır; isterseniz `config.py` içinde doğrudan değiştirebilirsiniz (genelde `.env` kullanmak daha iyidir).

| Değişken | Dosya konumu | Ne işe yarar? | Varsayılan / Not |
|----------|--------------|----------------|-------------------|
| `PROJECT_ROOT` | `config.py` | Proje kök dizini; otomatik hesaplanır. | Genelde **değiştirmeyin**. |
| `DATABASE_PATH` | `config.py` (env’den okunur) | Veritabanı dosya yolu. | `.env` ile veya burada varsayılan: `db/dnd.db` |
| `DISCORD_TOKEN` | `config.py` (env’den) | Bot token. | **Mutlaka** `.env`’de tanımlayın. |
| `COMMAND_PREFIX` | `config.py` (env’den) | Prefix. | `.env`: `COMMAND_PREFIX=!` |
| `BOT_NAME`, `BOT_DESCRIPTION` | `config.py` | Bot adı ve kısa açıklama (metin). | İsterseniz burada değiştirin. |
| `LOG_CATEGORY_NAME` | `config.py` | Discord’da log kategorisi adı. | `"Denetmen"` |
| `LOG_CHANNEL_NAME` | `config.py` | Log kanalı adı. | `"log"` |
| `BOT_KOMUT_CHANNEL_NAME` | `config.py` | Bot komut log kanalı adı. | `"bot komut"` |
| `ADMIN_ROLE_ID` | `config.py` (env’den) | Admin rol ID. | `.env`: `ADMIN_ROLE_ID=0` veya rol ID’si |
| `NABER_VIP_USER_ID` | `config.py` (env’den) | Naber özel kullanıcı ID. | `.env`: `NABER_VIP_USER_ID=0` veya kullanıcı ID’si |
| `COMMAND_COOLDOWN`, `ADMIN_COMMAND_COOLDOWN` | `config.py` | Komut bekleme süreleri (saniye). | İsterseniz sayıları değiştirin. |
| `MAX_MESSAGE_LENGTH`, `MAX_NAME_LENGTH`, `MAX_DESCRIPTION_LENGTH` | `config.py` | Maksimum uzunluk sınırları. | İhtiyaca göre değiştirilebilir. |

**Özet:** Çalıştırmak için **mutlaka** `.env` içinde `DISCORD_TOKEN` tanımlanmalıdır. Diğer her şey isteğe bağlı veya `.env` ile yönetilebilir.

---

## 3. Mesaj metinleri (naber özelliği) — `system/messageSystem.py`

“Naber” özelliğinde kullanılan **sabit mesajlar** bu dosyadaki değişkenlerden okunur. İstediğiniz metinlere göre düzenleyin:

| Değişken | Açıklama |
|----------|----------|
| `NABER_VIP_MESSAGE` | `NABER_VIP_USER_ID` ile belirtilen kullanıcı "naber" yazdığında gönderilecek **tek** mesaj. |
| `NABER_DEFAULT_MESSAGES` | Diğer kullanıcılar "naber" yazdığında **rastgele** seçilecek mesaj listesi (en az bir eleman olmalı). |

Dosyayı açıp bu iki değişkenin değerlerini kendi metinlerinizle değiştirmeniz yeterlidir.

---

## 4. Veritabanı tabloları

Veritabanı dosyası (`db/dnd.db`) ilk çalıştırmada boş olabilir. Tabloları oluşturmak için:

1. Botu çalıştırın.
2. Discord’da botun bulunduğu sunucuda, yetkili bir kullanıcı olarak slash komutlardan **`/veritabani_olustur`** komutunu kullanın.

Bu komut `db/dnd.db` (veya `DATABASE_PATH` ile verdiğiniz yolu) oluşturur ve tüm tabloları açar. Ayrıca Denetmen log kategorisi ve ilgili kanallar da bu komutla oluşturulur (config’teki kanal isimleri kullanılır).

---

## Özet kontrol listesi

- [ ] Python 3.8+ kuruldu.
- [ ] Proje klasörü sunucuda mevcut.
- [ ] Sanal ortam oluşturuldu ve aktif.
- [ ] `pip install -r requirements.txt` çalıştırıldı.
- [ ] Proje kökünde `.env` dosyası var ve içinde **DISCORD_TOKEN** yazıyor.
- [ ] İsteğe bağlı: `.env` içinde `ADMIN_ROLE_ID`, `NABER_VIP_USER_ID` vb. ayarlandı.
- [ ] `python main.py` ile bot başlatıldı.
- [ ] Discord’da `/veritabani_olustur` çalıştırıldı (tablolar ve log kanalları için).

Bu adımlar tamamlandığında proje yabancı bir bilgisayarda / sunucuda çalışır durumda olmalıdır.
