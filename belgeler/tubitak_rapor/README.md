# Araştırma raporu (kaynak belge)

Repo kökündeki **`Araştırma raporu - KerMA sentezi ve keratin ekstraksiyonu optimizasyonu.pdf`** dosyasını
üreten betikler. Belge, proje raporunun yazımında kullanılmak üzere hazırlanmış ayrıntılı bir kaynaktır:
üç modelin kuruluşu, deney öncesi koşul önerileri, kısıtlar nedeniyle yapılan uyarlamalar, 20 Aralık 2026
sentezi, pH ve tampon analizleri, 19 şekil, yapay zekâ beyan taslağı ve ekip katkı tablosu.

**Dokunulmayanlar:** `Sonuçlar.pdf` ve `Sonuçlar-maksimum verimde keratin elde etme koyun yününden.pdf`
deney öncesi hâlleriyle duruyor; bu belge onların yerine geçmez, onlara atıf yapar.

## Tek komut

```bash
.venv/bin/python belgeler/tubitak_rapor/rapor_uret.py
```

Sırayla: giriş dosyasını okur → modelleri çalıştırır → 19 şekli çizer → PDF'i üretir (~1 dk).

## Ölçüm sonuçlarını girme

1. `kendi_veri/rapor_girdileri.xlsx` dosyasını doldurun:
   - **NMR sonuçları:** her koşulun ¹H NMR derecesi, tekrar sayısı, SD, tarih, FTIR/DSC notu, kuru KerMA kütlesi.
   - **Eksik bilgiler:** keratin ekstraksiyonunun ayrıntıları (yün miktarı, reaktifler, diyaliz, liyofilizasyon).
   - Ölçülmeyen hücre **boş bırakılır**; belge o yeri "[Tamamlanacak: …]" diye işaretler.
2. `.venv/bin/python belgeler/tubitak_rapor/girdileri_isle.py` — girilen dereceleri `kendi_veri/KerMA_L_satirlari.csv`
   dosyasına L satırı olarak yazar. Yün miktarı **kesin** girildiyse keratin kaydını da oluşturur.
3. `.venv/bin/python kerma_model.py --yontem NMR` — modeli kendi verinizle yeniden eğitir.
4. `.venv/bin/python belgeler/tubitak_rapor/rapor_uret.py` — şekilleri ve belgeyi yeniler.

Şekil 18 ve 19 ölçülen değerlerle dolar; bölüm 5.4'teki yorum cümleleri `yorum.py`'deki kurallara göre üretilir.

## Dosyalar

| dosya | işi |
|---|---|
| `ortak.py` | yollar ve 20 Aralık sentezinin gerçekleşen koşulları |
| `girdileri_isle.py` | giriş Excel'ini oluşturur ve okur; L satırlarını ve keratin kaydını yazar |
| `veriler.py` | modelleri çalıştırıp bütün sayıları `rapor_verileri.json` dosyasına toplar |
| `sekil_ortak.py` | şekillerin ortak biçimi (renkler, eksen düzeni, Türkçe sayı biçimi) |
| `sekiller.py` | 19 şekil → `sekiller/*.png` (300 dpi) ve `sekiller/sekiller.json` |
| `yorum.py` | NMR girilince bölüm 5.4'ün yorum cümlelerini üretir |
| `rapor_pdf.py` | PDF (A4, Times New Roman 12, 2,5 cm kenar, iki yana yaslı) |
| `rapor_uret.py` | hepsini sırayla çalıştırır |

## Deneme çalıştırması

Repodaki giriş dosyasına, L satırlarına ve PDF'e dokunmadan denemek için:

```bash
.venv/bin/python belgeler/tubitak_rapor/rapor_uret.py --girdi <kopya.xlsx> --cikti <klasör>
```

## Kendini sınama

`veriler.py`, ürettiği sayıları daha önce yayımlanmış sonuçlarla karşılaştırır (Sonuçlar PDF'lerindeki
koşul tahminleri, keratin verimi, damla hacmi, doğrulama hataları). Biri tutmazsa betik durur ve belge
üretilmez; böylece modellerde bir değişiklik olduğunda belge sessizce eski sayılarla üretilmez.
