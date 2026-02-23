# DenetmenBot

Discord Bot Projesi - Minimal altyapı

Bu proje, Discord sunucuları için geliştirilmiş bir bot projesidir. Temiz ve sade bir yapı ile başlamak için tasarlanmıştır.

## Özellikler

- Minimal ve temiz kod yapısı
- Discord.py kütüphanesi ile geliştirilmiş
- Kolay genişletilebilir mimari
- Environment variable ile token yönetimi

## Kurulum

1. Bağımlılıkları yükleyin:
```bash
pip install -r requirements.txt
```

2. `.env` dosyası oluşturun ve Discord bot token'ınızı ekleyin:
```
DISCORD_TOKEN=your_bot_token_here
```

3. Botu başlatın:
```bash
python main.py
```

## Proje Yapısı

```
.
├── core/
│   └── DenetmenBot.py    # Ana bot sınıfı
├── main.py               # Bot başlatma dosyası
├── requirements.txt      # Python bağımlılıkları
└── README.md            # Bu dosya
```

## Gereksinimler

- Python 3.8+
- Discord Bot Token ([Discord Developer Portal](https://discord.com/developers/applications))
