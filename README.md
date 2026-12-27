# Kanal listesi yenileyici

Kanal adlarını ve sabit yayın adreslerini `channels.json` dosyasında düzenleyin. Program yönlendirme sonunda alınan M3U8 adreslerini, kanal adlarıyla birlikte `kanallar.m3u` dosyasına yazar.

## Kanal ekleme

`channels.json` içindeki listeye aşağıdaki biçimde yeni bir kayıt ekleyin. Kayıtların arasına virgül koyun.

```json
{
  "id": "kanal3",
  "name": "Kanalın adı",
  "url": "https://ornek.com/kanal",
  "enabled": true
}
```

- `id` her kanal için benzersiz olmalı. Harf, rakam, alt çizgi, nokta ve kısa çizgi kullanılabilir.
- `name` oynatıcıda görünen kanal adıdır. Türkçe karakter kullanılabilir.
- `url` doğrudan M3U8 adresi veya M3U8 adresine HTTP yönlendirmesi yapan adrestir.
- `enabled` değerini `false` yaparsanız kanal listeden çıkarılır.

Örnek ikinci kanal kapalı gelir. Adını ve adresini değiştirip etkinleştirebilirsiniz.

## GitHub üzerinde çalıştırma

1. Bu klasörün **içeriğini**, `.github` klasörü dahil, GitHub deponuza yükleyin.
2. Depoda **Settings → Actions → General → Workflow permissions** bölümünde yazma izninin kullanılabilir olduğunu kontrol edin. İş akışı `contents: write` izni ister. Depo veya kuruluş kuralları yazmayı engelleyebilir.
3. **Actions → M3U listesini güncelle → Run workflow** ile ilk çalıştırmayı başlatın.
4. Başarılı çalıştırmadan sonra `kanallar.m3u` dosyasını açın. Zamanlama varsayılan dalda yaklaşık 10 dakikada bir çalışır. GitHub yoğunluk nedeniyle geciktirebilir veya bazı çalıştırmaları atlayabilir.

QMPlay2 için dosyanın **Raw** bağlantısını kullanabilirsiniz. Özel depolarda bağlantı oturum açmadan erişilebilir değildir. Her yenileme dosyayı değiştirirse yeni bir Git commit oluşur. Herkese açık depoda yayın adresleri ve geçmişteki sürümleri herkese görünür. Yalnızca paylaşmaya yetkili olduğunuz adresleri kullanın.

## Yerel çalıştırma

Python 3.10 veya üstü gerekir. Windows'ta `baslat.bat` dosyasını açın. Program 600 saniyede bir yeniler. Durdurmak için Ctrl+C kullanın.

```text
python yenile.py
python yenile.py --watch
```

İlk komut tek sefer çalışır. Oynatıcı açık bir listeyi kendiliğinden yeniden okumayabilir. Gerekirse listeyi yeniden açın.

## Hata durumları

Bir kanal yenilenemezse varsa önceki adresi korunur. Yeni bir kanalın önceki adresi yoksa o çalıştırmada eklenmez. Kısmi başarısızlıkta iş akışı hata bildirir ve başarılı değişiklikleri kaydeder. Hiçbir kanal alınamaz ve eski kayıt da yoksa dosya değiştirilmez. Eski adreslerin süresi dolmuş olabilir.

Program HTTP yönlendirmelerini izler. JavaScript çalıştırmaz. GitHub sunucusundan erişim sağlayıcının koşullarına bağlıdır ve burada canlı GitHub çalıştırması doğrulanmamıştır.

## Testler

```text
python -m unittest discover -s tests
```
