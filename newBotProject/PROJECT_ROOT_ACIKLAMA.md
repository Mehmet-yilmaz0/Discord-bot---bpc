# PROJECT_ROOT neden bu şekilde kullanıldı?

`config.py` içinde proje kök dizini şu satırla hesaplanıyor:

```python
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
```

## Ne işe yarar?

1. **`__file__`**: Bu değişken, çalışan Python dosyasının (burada `config.py`) dosya sistemindeki yoludur. Hangi bilgisayarda veya sunucuda çalışırsa çalışsın, o ortamdaki gerçek yolu verir.

2. **`os.path.abspath(__file__)`**: Bu yol mutlak (tam) hale getirilir (örn. `C:\...\newBotProject\config.py` veya `/home/user/newBotProject/config.py`).

3. **`os.path.dirname(...)` (bir kez)**: `config.py` dosyasının bulunduğu klasör = **proje kökü** (örn. `newBotProject`). Bu projede `config.py` kök dizinde olduğu için tek `dirname` yeterlidir.

Böylece `PROJECT_ROOT` her zaman, projenin kopyalandığı yere göre **otomatik** olarak doğru kök dizini gösterir.

## Neden sabit path kullanılmadı?

Sabit bir path (ör. `"c:\\Users\\asus\\Projects\\discord-bot\\newBotProject"`) yalnızca o bilgisayarda doğru olur. Proje başka bir sunucuya veya farklı bir kullanıcı dizinine taşındığında path yanlış olur ve `db/`, `.cursor/` gibi yollar çalışmaz. Dinamik hesaplama ile proje nereye taşınırsa taşınsın, çalışan `config.py` dosyasının konumuna göre kök dizin bulunur; böylece proje **bilgisayar ve sunucudan bağımsız** çalışır.
